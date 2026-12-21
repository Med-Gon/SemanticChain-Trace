from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.core.knowledge_graph import kg_service
from app.api.v1.auth import get_current_user
from typing import List, Dict, Any

router = APIRouter()

class SparqlQuery(BaseModel):
    query: str

@router.post("/query")
async def run_sparql(payload: SparqlQuery, current_user: Any = Depends(get_current_user)):
    """
    F5.2: Endpoint SPARQL 1.1 privé.
    Permet d'exécuter n'importe quelle requête SELECT sur le graphe.
    """
    try:
        results = kg_service.g.query(payload.query)
        
        output = []
        for row in results:
            row_dict = {}
            for i, var in enumerate(results.vars):
                row_dict[str(var)] = str(row[i])
            output.append(row_dict)
            
        return {
            "query": payload.query,
            "vars": [str(v) for v in results.vars],
            "results": output
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SPARQL Error: {str(e)}")

@router.get("/templates")
async def get_templates():
    """
    F5.5: Requêtes pré-configurées (bibliothèque de templates).
    """
    return {
        "full_traceability": "SELECT ?step ?date WHERE { ?lot trace:involvedIn ?event . ?event a ?type }",
        "regional_inventory": "SELECT ?lot WHERE { ?farm trace:region 'Larache' . ?lot trace:producedBy ?farm }",
        "incident_report": "SELECT ?lot ?reason WHERE { ?lot a domain:QualityViolation . ?lot domain:reason ?reason }"
    }
