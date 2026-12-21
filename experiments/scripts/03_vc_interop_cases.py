"""Generate signed credentials plus tampered variants, verify them with the
middleware's own verifier, and write them for the independent Node.js
verifier (experiments/interop/verify.mjs).
Usage: python 03_vc_interop_cases.py <out_json>
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "middleware" / "backend"))
from app.bridge.pipeline_v2 import SemanticBridgePipeline  # noqa: E402
from app.core.ledger import HashChainLedger  # noqa: E402
from app.core.signing import Ed25519Issuer, verify  # noqa: E402

pipe = SemanticBridgePipeline(HashChainLedger(), issuer=Ed25519Issuer(seed=b"\x07" * 32))
vc = pipe.process({"batch_id": "LOT-2026-001", "farm_name": "Coop Larache",
                   "region": "Larache", "variety": "Festival", "brix": 7.8})["vc"]

cases = [("valid credential", vc)]
c = copy.deepcopy(vc); c["credentialSubject"]["trustScore"] = 0.2
cases.append(("subject field altered (trustScore)", c))
c = copy.deepcopy(vc); c["credentialSubject"]["region"] = "Souss-Massa"
cases.append(("subject field altered (region)", c))
c = copy.deepcopy(vc); c["validFrom"] = "2025-01-01T00:00:00Z"
cases.append(("issuance date altered", c))
c = copy.deepcopy(vc); c["proof"]["created"] = "2025-01-01T00:00:00Z"
cases.append(("proof options altered", c))
other = Ed25519Issuer(seed=b"\x09" * 32)
c = copy.deepcopy(vc); c["issuer"] = other.did
c["proof"]["verificationMethod"] = other.verification_method
cases.append(("issuer and key swapped, old signature kept", c))
c = copy.deepcopy(vc); pv = c["proof"]["proofValue"]
c["proof"]["proofValue"] = pv[:-2] + ("A" if pv[-2] != "A" else "B") + pv[-1]
cases.append(("signature value corrupted", c))
resigned = other.sign({k: v for k, v in vc.items() if k != "proof"})
cases.append(("re-signed by a key not matching the issuer", resigned))

rows = []
for label, doc in cases:
    ok, why = verify(doc)
    rows.append({"label": label, "python_verified": ok, "python_reason": why})
Path(sys.argv[1]).write_text(json.dumps([{"label": l, "vc": d} for l, d in cases], indent=1))
print(json.dumps(rows, indent=1))
