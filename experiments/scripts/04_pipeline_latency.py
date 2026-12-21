"""End-to-end latency of the Semantic Bridge pipeline, stage by stage.

Synthetic harvest records (Moroccan strawberry scenario) are pushed one
by one through SemanticBridgePipeline. Each record carries a real image
from the held-out test split, scored by the fine-tuned YOLOv8 model.

Usage:
  python 04_pipeline_latency.py --ledger hashchain --n 500 --tag hc
  python 04_pipeline_latency.py --ledger ganache --rpc http://127.0.0.1:8545 --n 500 --tag g0
"""
import argparse
import csv
import json
import random
import statistics as st
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "middleware" / "backend"))

from rdflib import Graph  # noqa: E402

from app.ai_engine.vision.quality_detector import StrawberryQualityDetector  # noqa: E402
from app.bridge.pipeline_v2 import SemanticBridgePipeline  # noqa: E402
from app.core.ledger import EthereumLedger, HashChainLedger  # noqa: E402
from app.core.signing import Ed25519Issuer  # noqa: E402

FARMS = [("Coop Larache", "Larache"), ("Ferme Ksar", "Larache"),
         ("Coop Moulay Bousselham", "Kenitra"), ("Domaine Gharb", "Kenitra"),
         ("Ferme Sidi Slimane", "Kenitra"), ("Coop Souss", "Souss-Massa"),
         ("Ferme Chtouka", "Souss-Massa"), ("Domaine Tadla", "Beni Mellal"),
         ("Coop Loukkos", "Larache"), ("Ferme Mnasra", "Kenitra")]
VARIETIES = ["Festival", "Fortuna", "Sabrina", "San Andreas", "Camarosa"]


def pct(xs, q):
    xs = sorted(xs)
    k = (len(xs) - 1) * q
    f, c = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", choices=["hashchain", "ganache"], required=True)
    ap.add_argument("--rpc", default="http://127.0.0.1:8545")
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--warmup", type=int, default=20)
    ap.add_argument("--model", default=str(ROOT / "runs" / "yolov8s_seed0" / "weights" / "best.pt"))
    ap.add_argument("--images", default=str(ROOT / "data" / "yolo" / "test" / "images"))
    ap.add_argument("--no-vision", action="store_true")
    ap.add_argument("--reason-every", type=int, default=1)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    random.seed(a.seed)

    ledger = HashChainLedger() if a.ledger == "hashchain" else \
        EthereumLedger(a.rpc, ROOT.parent / "middleware" / "contracts" / "Traceability.sol")
    det = None if a.no_vision else StrawberryQualityDetector(model_path=a.model)
    if det is not None and not det.is_finetuned:
        raise SystemExit("fine-tuned model not loaded")
    kg = Graph()
    for ttl in (ROOT.parent / "middleware" / "ontologies").glob("*.ttl"):
        kg.parse(ttl, format="turtle")
    pipe = SemanticBridgePipeline(ledger, detector=det, kg=kg,
                                  issuer=Ed25519Issuer(seed=b"\x01" * 32),
                                  reason_every=a.reason_every)
    images = sorted(Path(a.images).glob("*.jpg"))

    def record(i):
        farm, region = random.choice(FARMS)
        return {"batch_id": f"STR-{a.tag}-{i:05d}", "farm_name": farm,
                "region": region, "variety": random.choice(VARIETIES),
                "brix": round(random.gauss(8.0, 1.0), 1)}

    for i in range(a.warmup):  # warm caches, CUDA context, SPARQL parser
        pipe.process(record(-1 - i), None if det is None else str(images[i % len(images)]))

    rows, t_start = [], time.perf_counter()
    for i in range(a.n):
        img = None if det is None else str(images[i % len(images)])
        r = pipe.process(record(i), img)
        row = {"i": i, **{k: round(v, 3) for k, v in r["timings"].items()},
               "kg_size": r["kg_size"], "inferred": r["inferred"],
               "trust_score": r["trust"]["final_score"], "conforms": r["conforms"]}
        if r.get("evt_ref"):
            row["evt_submit_ms"] = round(r["evt_ref"]["submit_ms"], 3)
            row["evt_inclusion_ms"] = round(r["evt_ref"]["inclusion_ms"], 3)
            row["gas"] = r["evt_ref"].get("gas", "")
        rows.append(row)
    wall = time.perf_counter() - t_start

    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with (out / f"latency_{a.tag}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[-1]))
        w.writeheader()
        w.writerows(rows)
    stages = [k for k in rows[0] if k not in ("i", "kg_size", "inferred", "trust_score", "conforms", "gas")]
    summ = {"tag": a.tag, "ledger": a.ledger, "n": a.n, "vision": det is not None,
            "wall_s": round(wall, 2), "throughput_eps": round(a.n / wall, 2),
            "kg_size_final": rows[-1]["kg_size"], "stages": {}}
    for s in stages:
        xs = [r[s] for r in rows if s in r and r[s] != ""]
        summ["stages"][s] = {"mean": round(st.mean(xs), 2), "sd": round(st.pstdev(xs), 2),
                             "p50": round(pct(xs, .5), 2), "p95": round(pct(xs, .95), 2),
                             "p99": round(pct(xs, .99), 2), "max": round(max(xs), 2)}
    (out / f"latency_{a.tag}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
