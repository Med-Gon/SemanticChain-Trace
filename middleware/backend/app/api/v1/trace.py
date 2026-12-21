from fastapi import APIRouter, HTTPException
import base64
import hashlib
import json
import os
import tempfile
from app.schemas.trace import HarvestEvent
from app.bridge.mapper import SemanticMapper
from app.core.knowledge_graph import kg_service
from app.core.credentials import credential_service
from app.core.blockchain import blockchain_service
from app.core.ai_service import ai_service

router = APIRouter()
mapper = SemanticMapper()

@router.get("/ontology/classes")
async def get_ontology_classes():
    """
    Retourne la liste des classes définies dans les ontologies (Product, Lot, etc.)
    """
    return kg_service.get_classes()


@router.get("/graph")
async def get_graph():
    """
    Retourne l'ensemble du Knowledge Graph au format nodes/links pour D3.js
    """
    return kg_service.get_graph_data()

@router.get("/blockchain")
async def get_blockchain():
    """
    Retourne l'historique complet des blocs (le Ledger)
    """
    return blockchain_service.get_chain()

@router.get("/history")
async def get_history():
    """
    Retourne la liste de toutes les récoltes enregistrées via SPARQL
    """
    return kg_service.get_harvests()

# --- Semantic Bridge pipeline (research revision) ----------------------
# One pipeline per process: fine-tuned YOLOv8 detector, Ed25519 issuer
# (did:key) and the in-process hash-chain ledger. Set SCT_LEDGER_RPC and
# SCT_CONTRACT to anchor on an EVM node instead.
_PIPELINE = None


def _get_pipeline():
    global _PIPELINE
    if _PIPELINE is None:
        from app.ai_engine.vision.quality_detector import StrawberryQualityDetector
        from app.bridge.pipeline_v2 import SemanticBridgePipeline
        from app.core.ledger import HashChainLedger, EthereumLedger
        from app.core.signing import Ed25519Issuer
        rpc, contract = os.getenv("SCT_LEDGER_RPC"), os.getenv("SCT_CONTRACT")
        ledger = EthereumLedger(rpc, contract) if rpc and contract else HashChainLedger()
        if isinstance(ledger, HashChainLedger):
            ledger._chain = blockchain_service  # same chain as the ledger page
        seed = os.getenv("SCT_ISSUER_SEED")
        issuer = Ed25519Issuer(seed=bytes.fromhex(seed)) if seed else Ed25519Issuer()
        _PIPELINE = SemanticBridgePipeline(
            ledger, detector=StrawberryQualityDetector(os.getenv("SCT_MODEL_PATH")),
            issuer=issuer, kg=kg_service.g, reason_every=50)
    return _PIPELINE


def _save_image(data_url: str) -> str:
    """Write a base64 data URL to a temporary file and return its path."""
    header, _, payload = data_url.partition(",")
    ext = ".png" if "png" in header else ".jpg"
    fd, path = tempfile.mkstemp(suffix=ext)
    with os.fdopen(fd, "wb") as fh:
        fh.write(base64.b64decode(payload or header))
    return path


@router.post("/harvest")
async def record_harvest(event: HarvestEvent):
    """
    Run one harvest event through the Semantic Bridge: YOLOv8 audit, RDF
    mapping, SHACL validation, coherence checks, event anchoring, trust
    score, signed credential (eddsa-jcs-2022), credential anchoring and
    merge into the knowledge graph.
    """
    from app.core.signing import verify
    image_path = None
    try:
        rec = event.dict()
        if rec.get("image"):
            image_path = _save_image(rec["image"])
        rec.pop("image", None)
        out = _get_pipeline().process(rec, image_path=image_path)
        ok, reason = verify(out["vc"])
        trust = out["trust"]

        if trust.get("recommendation") == "DANGER":
            from app.api.v1.iot import alerts_db
            alerts_db.insert(0, {
                "id": len(alerts_db) + 1,
                "type": "Trust veto",
                "batch": event.batch_id,
                "detail": "; ".join(trust.get("override_reasons") or out["issues"]) or "low trust score",
                "severity": "Critical",
                "time": "À l'instant",
            })

        return {
            "status": "success",
            "ai_analysis": out["ai"],
            "shacl": {"conforms": out["conforms"], "violations": out["shacl_violations"]},
            "issues": out["issues"],
            "trust_metrics": trust,
            "verifiable_credential": out["vc"],
            "verification": {"verified": ok, "reason": reason},
            "event_anchor": out["evt_ref"],
            "credential_anchor": out["vc_ref"],
            "vc_digest": out["vc_digest"],
            "rdf_output": out["graph"].serialize(format="turtle"),
            "timings_ms": {k: round(v, 1) for k, v in out["timings"].items()},
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
