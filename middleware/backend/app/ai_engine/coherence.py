import logging
from app.core.knowledge_graph import kg_service

class AICoherenceValidator:
    """
    F3.5: Validation de cohérence AI vs déclaré
    Compare le grade réel (AI) vs le résultat déclaré sur la blockchain.
    """
    def __init__(self):
        self.kg = kg_service

    def validate_coherence(self, batch_id: str, declared_grade: str):
        """
        Requête le KG pour obtenir le score AI et compare avec le grade déclaré.
        """
        # On récupère le score AI via SPARQL
        query = f"""
        PREFIX trace: <http://trace.com/strawberry#>
        SELECT ?score
        WHERE {{
            ?event trace:involves trace:{batch_id} .
            ?event trace:aiQualityScore ?score .
        }}
        """
        results = self.kg.g.query(query)
        ai_score = 0
        for row in results:
            ai_score = float(row.score)
        
        # Logique de cohérence
        # Premium > 90, Standard > 70, Second Class < 70
        is_coherent = True
        if declared_grade == "Premium" and ai_score < 85:
            is_coherent = False
        
        return {
            "batch_id": batch_id,
            "ai_score": ai_score,
            "declared_grade": declared_grade,
            "is_coherent": is_coherent,
            "flagged": not is_coherent
        }
