from fastapi import APIRouter, HTTPException, BackgroundTasks
import logging
from app.schemas.iot import IoTData

router = APIRouter()
logger = logging.getLogger(__name__)

# Stockage temporaire pour la démo
alerts_db = []
telemetry_history = [] # Pour les graphiques live

from datetime import datetime
from typing import Optional

@router.post("/telemetry")
async def receive_telemetry(data: IoTData):
    """
    F6.3: Intégration capteurs IoT.
    Reçoit les données de température et de géolocalisation en temps réel.
    """
    # Stocker dans l'historique live (limité à 20 points)
    telemetry_history.insert(0, {
        "time": datetime.now().strftime("%H:%M:%S"),
        "temp": data.temperature,
        "hum": data.humidity
    })
    if len(telemetry_history) > 20: telemetry_history.pop()

    # 1. Règle de Seuil classique (Température)
    if data.temperature > 8.0:
        alert = {
            "id": len(alerts_db) + 1,
            "type": "Cold Chain Breached",
            "batch": data.batch_id,
            "detail": f"Température critique détectée: {data.temperature}°C (Seuil: 8°C)",
            "severity": "Critical",
            "time": "À l'instant"
        }
        alerts_db.insert(0, alert)
        return {"status": "warning", "message": "Threshold Alert recorded", "data": alert}
    
    # 2. Semantic Deduction Rule (OWL Logic Integration)
    # We query the Knowledge Graph for the actual batch quality score computed during harvest audit.
    from app.core.knowledge_graph import kg_service
    
    query = f"""
    PREFIX trace: <http://trace.com/strawberry#>
    SELECT ?score
    WHERE {{
        ?event trace:involves trace:{data.batch_id} .
        ?event trace:aiQualityScore ?score .
    }}
    """
    try:
        results = kg_service.g.query(query)
        actual_quality_score = 100.0  # Default assumption
        for row in results:
            actual_quality_score = float(row.score)
            
        logger.info(f"Retrieved KG quality score for {data.batch_id}: {actual_quality_score}")
    except Exception as e:
        logger.warning(f"Failed to query KG for batch {data.batch_id}: {e}. Falling back to default.")
        actual_quality_score = 100.0

    if data.humidity > 80.0 and actual_quality_score < 85.0:
        alert = {
            "id": len(alerts_db) + 1,
            "type": "Semantic Inference",
            "batch": data.batch_id,
            "detail": f"OWL DEDUCTION: High risk of mold (Humidity: {data.humidity}% > 80% + KG Quality: {actual_quality_score} < 85).",
            "severity": "Warning",
            "time": "À l'instant"
        }
        alerts_db.insert(0, alert)
        return {"status": "warning", "message": "Semantic Deduction recorded", "data": alert}
        
    return {"status": "success", "received": data}

@router.get("/alerts")
async def get_alerts():
    return alerts_db

@router.get("/history")
async def get_history():
    return telemetry_history
