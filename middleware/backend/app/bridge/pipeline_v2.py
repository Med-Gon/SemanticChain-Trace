"""Instrumented Semantic Bridge pipeline (research revision).

Stage order (fixes the original endpoint, which scored trust before
anchoring and therefore always triggered the blockchain override):
  1 vision      : fine-tuned YOLOv8 quality audit (optional image)
  2 mapping     : EPCIS/PROV-aligned RDF mapping
  3 shacl       : SHACL validation of the mapped graph   -> C_br
  4 coherence   : SPARQL checks against the knowledge graph -> C_sem
  5 anchor_evt  : anchor the event digest on the ledger   -> C_bc
  6 trust       : non-compensatory composite trust score
  7 vc          : issue and sign a W3C VC (eddsa-jcs-2022)
  8 anchor_vc   : anchor the VC digest on the ledger
  9 kg_insert   : merge graph into the KG and run OWL 2 RL subset rules
Every stage is timed with time.perf_counter().
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import time

from rdflib import Graph

from app.bridge.mapper_v2 import DATA, SW, _slug, map_harvest, validate
from app.bridge.reasoner import SemanticReasoner
from app.bridge.trust_engine import HybridTrustEngine
from app.core.signing import Ed25519Issuer, jcs

GRADE_MIN = {"Premium": 90.0, "Standard": 70.0, "Second_Class": 50.0}


class SemanticBridgePipeline:
    def __init__(self, ledger, detector=None, issuer: Ed25519Issuer | None = None,
                 kg: Graph | None = None, weights: dict | None = None,
                 reason_every: int = 1):
        self.ledger = ledger
        self.detector = detector
        self.issuer = issuer or Ed25519Issuer()
        self.kg = kg if kg is not None else Graph()
        self.trust = HybridTrustEngine(weights=weights)
        self.reason_every = reason_every
        self._n = 0

    # -- component checks ------------------------------------------------
    def _coherence(self, rec: dict, ai_score) -> tuple[float, list]:
        issues = []
        lot = DATA[f"lot/{_slug(rec.get('batch_id', ''))}"]
        farm = DATA[f"farm/{_slug(rec.get('farm_name', ''))}"]
        q = """ASK { ?lot <%s> ?f . FILTER(?f != <%s>) }""" % (SW.producedBy, farm)
        if self.kg.query(q, initBindings={"lot": lot}).askAnswer:
            issues.append("lot already registered with another producer")
        declared = rec.get("declared_grade")
        if declared in GRADE_MIN and ai_score is not None and \
                ai_score < GRADE_MIN[declared] - 5.0:
            issues.append(f"declared grade {declared} vs AI score {ai_score}")
        return (0.0 if issues else 1.0), issues

    # -- main entry ------------------------------------------------------
    def process(self, rec: dict, image_path: str | None = None,
                ledger_up: bool = True) -> dict:
        t, out = {}, {"batch_id": rec.get("batch_id")}
        now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0) \
            .isoformat().replace("+00:00", "Z")

        s = time.perf_counter()
        ai = None
        if image_path and self.detector is not None:
            ai = self.detector.analyze_image(image_path)
        t["vision"] = (time.perf_counter() - s) * 1000
        ai_score = ai["quality_score"] if ai else None
        rec = dict(rec, ai_quality_score=ai_score)

        s = time.perf_counter()
        g = map_harvest(rec, now)
        t["mapping"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        conforms, n_viol, _ = validate(g)
        t["shacl"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        c_sem, issues = self._coherence(rec, ai_score)
        t["coherence"] = (time.perf_counter() - s) * 1000

        digest = hashlib.sha256(jcs({k: v for k, v in rec.items()
                                     if k != "image"})).hexdigest()
        s = time.perf_counter()
        anchored, evt_ref = False, None
        if ledger_up:
            try:
                evt_ref = self.ledger.anchor(rec.get("batch_id", ""), "HARVEST",
                                             rec.get("region", ""), digest)
                anchored = True
            except Exception as exc:  # node down, tx reverted
                issues.append(f"anchoring failed: {exc}")
        t["anchor_evt"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        comps = {"blockchain": 1.0 if anchored else 0.0,
                 "bridge": 1.0 if conforms else 0.0,
                 "ai": None if ai_score is None else ai_score / 100.0,
                 "semantic": c_sem}
        trust = self.trust.aggregate(comps)
        t["trust"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        vc = {
            "@context": ["https://www.w3.org/ns/credentials/v2"],
            "type": ["VerifiableCredential", "StrawberryLotCredential"],
            "issuer": self.issuer.did,
            "validFrom": now,
            "credentialSubject": {
                "id": str(DATA[f"lot/{_slug(rec.get('batch_id', ''))}"]),
                "batchId": rec.get("batch_id"), "farm": rec.get("farm_name"),
                "region": rec.get("region"), "brix": rec.get("brix"),
                "aiQualityScore": ai_score,
                "aiMethod": ai.get("method") if ai else None,
                "trustScore": trust["final_score"],
                "trustComponents": trust.get("components", {}),
                "eventDigest": digest,
            },
        }
        vc = self.issuer.sign(vc, created=now)
        t["vc"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        vc_digest = hashlib.sha256(jcs(vc)).hexdigest()
        vc_ref = None
        if anchored:
            vc_ref = self.ledger.anchor(rec.get("batch_id", ""), "VC",
                                        rec.get("region", ""), vc_digest)
        t["anchor_vc"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        inferred = 0
        if conforms:
            self.kg += g
            self._n += 1
            if self.reason_every and self._n % self.reason_every == 0:
                inferred = SemanticReasoner(self.kg).run_all()["total_inferred"]
        t["kg_insert"] = (time.perf_counter() - s) * 1000

        t["total"] = sum(t.values())
        out.update(timings=t, trust=trust, conforms=conforms,
                   shacl_violations=n_viol, issues=issues, vc=vc,
                   vc_digest=vc_digest, anchored=anchored,
                   evt_ref=evt_ref, vc_ref=vc_ref, ai=ai,
                   inferred=inferred, kg_size=len(self.kg), graph=g)
        return out
