"""Issue one credential through the full pipeline with the fine-tuned
YOLOv8s detector, for the listing in the paper, and check it.
Usage: python 07_sample_credential.py <image> <out_json>
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "middleware" / "backend"))
from app.ai_engine.vision.quality_detector import StrawberryQualityDetector  # noqa: E402
from app.bridge.pipeline_v2 import SemanticBridgePipeline  # noqa: E402
from app.core.ledger import HashChainLedger  # noqa: E402
from app.core.signing import Ed25519Issuer, verify  # noqa: E402

det = StrawberryQualityDetector(model_path=str(ROOT / "runs" / "yolov8s_seed0" / "weights" / "best.pt"))
pipe = SemanticBridgePipeline(HashChainLedger(), detector=det, issuer=Ed25519Issuer(seed=b"\x07" * 32))
out = pipe.process({"batch_id": "LOT-2026-0117", "farm_name": "Coop Larache", "region": "Larache",
                    "variety": "Festival", "brix": 7.8}, image_path=sys.argv[1])
vc = out["vc"]
print(json.dumps(vc, indent=1))
print("verify:", verify(vc))
Path(sys.argv[2]).write_text(json.dumps(vc, indent=1))
