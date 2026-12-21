"""Fault-injection evaluation of the composite trust score.

Events go through the real SemanticBridgePipeline (SHACL, SPARQL
coherence, ledger, signing). Event classes:
  clean      : valid record, AI score drawn from a high-quality
               distribution (SIMULATED: the public dataset has no healthy
               fruit images)
  clean_noimg: valid record without image (AI component unavailable)
  diseased   : valid record + REAL test image of a fruit disease, scored
               by the fine-tuned YOLOv8 model
  invalid    : schema violation (missing producer or Brix out of range)
  duplicate  : lot id already registered by another producer
  ledger_down: anchoring unavailable
  grade_lie  : declared "Premium" while the AI score is 55-80 (SIMULATED)
Ground truth: clean/clean_noimg must be accepted, every other class flagged.
The component vectors are then re-aggregated with four rules and with
+/-20% weight perturbations.
"""
import argparse
import csv
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "middleware" / "backend"))
from rdflib import Graph  # noqa: E402

from app.ai_engine.vision.quality_detector import StrawberryQualityDetector  # noqa: E402
from app.bridge.pipeline_v2 import SemanticBridgePipeline  # noqa: E402
from app.core.ledger import HashChainLedger  # noqa: E402

W0 = {"blockchain": 0.25, "bridge": 0.20, "ai": 0.40, "semantic": 0.15}
VETO = {"blockchain": 0.0, "bridge": 0.4, "ai": 0.3, "semantic": 0.0}
FRUIT = ("anthracnose_fruit_rot", "gray_mold", "powdery_mildew_fruit")


class MixedDetector:
    def __init__(self, real):
        self.real = real

    def analyze_image(self, path):
        if path.startswith("sim:"):
            return {"quality_score": float(path[4:]), "method": "simulated"}
        return self.real.analyze_image(path)


def agg(comps, rule, w=W0):
    act = {k: v for k, v in comps.items() if v is not None}
    tw = sum(w[k] for k in act)
    if rule == "min":
        return min(act.values())
    if rule == "geo":
        return math.exp(sum(w[k] * math.log(max(v, 1e-6)) for k, v in act.items()) / tw)
    lin = sum(w[k] * v for k, v in act.items()) / tw
    if rule == "linear":
        return lin
    if rule == "noncomp":
        return 0.0 if any(v <= VETO[k] for k, v in act.items()) else lin
    raise ValueError(rule)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(ROOT / "runs" / "yolov8s_seed0" / "weights" / "best.pt"))
    ap.add_argument("--n-clean", type=int, default=500)
    ap.add_argument("--n-fault", type=int, default=100)
    ap.add_argument("--accept", type=float, default=0.8)
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    rnd = random.Random(a.seed)

    det = MixedDetector(StrawberryQualityDetector(model_path=a.model))
    kg = Graph()
    for ttl in (ROOT.parent / "middleware" / "ontologies").glob("*.ttl"):
        kg.parse(ttl, format="turtle")
    pipe = SemanticBridgePipeline(HashChainLedger(), detector=det, kg=kg, reason_every=0)
    test_imgs = sorted((ROOT / "data" / "yolo" / "test" / "images").glob("*.jpg"))
    fruit_imgs = [p for p in test_imgs if p.name.startswith(FRUIT)]

    farms = [("Coop Larache", "Larache"), ("Coop Souss", "Souss-Massa"),
             ("Domaine Gharb", "Kenitra"), ("Ferme Tadla", "Beni Mellal")]
    k = [0]

    def rec(**kw):
        k[0] += 1
        f, r = rnd.choice(farms)
        base = {"batch_id": f"LOT-{k[0]:05d}", "farm_name": f, "region": r,
                "variety": "Festival", "brix": round(rnd.gauss(8, 1), 1)}
        base.update(kw)
        return base

    def hi():  # simulated healthy-lot AI score
        return f"sim:{min(100.0, round(100 * rnd.betavariate(30, 1.5), 1))}"

    plan = []
    plan += [("clean", rec(), hi(), True) for _ in range(a.n_clean)]
    plan += [("clean_noimg", rec(), None, True) for _ in range(a.n_fault)]
    plan += [("diseased", rec(), str(p), True) for p in fruit_imgs]
    for i in range(a.n_fault):
        bad = rec(farm_name="") if i % 2 == 0 else rec(brix=rnd.choice([-3.0, 45.0]))
        plan.append(("invalid", bad, hi(), True))
    plan += [("ledger_down", rec(), hi(), False) for _ in range(a.n_fault)]
    plan += [("grade_lie", rec(declared_grade="Premium"),
              f"sim:{round(rnd.uniform(55, 80), 1)}", True) for _ in range(a.n_fault)]
    # duplicates: register originals first, then conflicting re-registrations
    dups = []
    for _ in range(a.n_fault):
        orig = rec()
        plan.insert(0, ("_seed", orig, hi(), True))
        other = [f for f in farms if f[0] != orig["farm_name"]][0]
        dups.append(("duplicate", dict(orig, farm_name=other[0], region=other[1]), hi(), True))
    plan += dups

    rows = []
    for cls, r, img, up in plan:
        out = pipe.process(r, img, ledger_up=up)
        comps = {"blockchain": 1.0 if out["anchored"] else 0.0,
                 "bridge": 1.0 if out["conforms"] else 0.0,
                 "ai": None if out["ai"] is None else out["ai"]["quality_score"] / 100.0,
                 "semantic": 0.0 if out["issues"] and not all(
                     i.startswith("anchoring") for i in out["issues"]) else 1.0}
        if cls == "_seed":
            continue
        rows.append({"cls": cls, **{f"C_{k_}": v for k_, v in comps.items()},
                     "pipeline_score": out["trust"]["final_score"],
                     **{r_: round(agg(comps, r_), 4) for r_ in ("linear", "noncomp", "min", "geo")}})

    res_dir = ROOT / "results"
    with (res_dir / "trust_events.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def decide(rule, w=W0, thr=a.accept):
        stats = defaultdict(lambda: [0, 0])
        for r in rows:
            comps = {k_[2:]: r[k_] for k_ in r if k_.startswith("C_")}
            flagged = agg(comps, rule, w) < thr
            stats[r["cls"]][0] += flagged
            stats[r["cls"]][1] += 1
        return {c: (v[0], v[1]) for c, v in stats.items()}

    report = {"n_events": len(rows), "accept_threshold": a.accept,
              "class_sizes": {c: n for c, (_, n) in decide("linear").items()},
              "flag_rates": {}, "sensitivity": {}, "threshold_sweep": {}}
    for rule in ("linear", "noncomp", "min", "geo"):
        d = decide(rule)
        clean_n = sum(d[c][1] for c in ("clean", "clean_noimg"))
        clean_f = sum(d[c][0] for c in ("clean", "clean_noimg"))
        fault_n = sum(v[1] for c, v in d.items() if not c.startswith("clean"))
        fault_f = sum(v[0] for c, v in d.items() if not c.startswith("clean"))
        report["flag_rates"][rule] = {
            "per_class": {c: round(f_ / n, 4) for c, (f_, n) in d.items()},
            "false_flag_rate_clean": round(clean_f / clean_n, 4),
            "detection_rate_faults": round(fault_f / fault_n, 4)}
    base = {r_: [agg({k_[2:]: x[k_] for k_ in x if k_.startswith("C_")}, r_) < a.accept for x in rows]
            for r_ in ("linear", "noncomp")}
    for rule in ("linear", "noncomp"):
        for comp in W0:
            for fac in (0.8, 1.2):
                w = dict(W0, **{comp: W0[comp] * fac})
                dec = [agg({k_[2:]: x[k_] for k_ in x if k_.startswith("C_")}, rule, w) < a.accept for x in rows]
                flips = sum(d1 != d2 for d1, d2 in zip(dec, base[rule]))
                report["sensitivity"][f"{rule}|{comp}|x{fac}"] = {
                    "flag_rate": round(sum(dec) / len(dec), 4),
                    "base_flag_rate": round(sum(base[rule]) / len(dec), 4),
                    "decision_flips": flips}
    for thr in (0.6, 0.7, 0.8, 0.9):
        for rule in ("linear", "noncomp"):
            d = decide(rule, thr=thr)
            cn = sum(d[c][1] for c in ("clean", "clean_noimg"))
            cf = sum(d[c][0] for c in ("clean", "clean_noimg"))
            fn = sum(v[1] for c, v in d.items() if not c.startswith("clean"))
            ff = sum(v[0] for c, v in d.items() if not c.startswith("clean"))
            report["threshold_sweep"][f"{rule}|{thr}"] = {
                "false_flag_rate_clean": round(cf / cn, 4),
                "detection_rate_faults": round(ff / fn, 4)}
    ai_dis = [r["C_ai"] for r in rows if r["cls"] == "diseased"]
    report["diseased_ai_score"] = {"n": len(ai_dis), "mean": round(sum(ai_dis) / len(ai_dis), 4),
                                   "min": min(ai_dis), "max": max(ai_dis),
                                   "share_at_or_below_veto_0.3": round(sum(x <= 0.3 for x in ai_dis) / len(ai_dis), 4)}
    (res_dir / "trust_eval.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
