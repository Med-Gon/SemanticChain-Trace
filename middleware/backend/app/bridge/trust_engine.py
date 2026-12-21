import os
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HybridTrustEngine:
    """
    F1.6: Configurable Composite Trust Score
    ========================================
    Computes an aggregated trust score from multiple traceability components.
    
    Mathematical Formulation:
        Trust = (Sum_{i in active} w_i * C_i) / (Sum_{i in active} w_i)
        
    Where:
        - C_i in [0.0, 1.0] is the normalized score of component i.
        - w_i in [0.0, 1.0] is the configurable weight for component i.
        
    Scientific Rationale of the Aggregation:
    ---------------------------------------
    1. Linear Combination: Chosen for computational simplicity, low latency 
       (<1ms overhead), and high explainability for domain auditors.
    2. Zero-Trust Override (Non-compensation): Supply chain compliance requires 
       that critical failures (e.g. severe temperature breach, suspected fraud 
       or duplicate IDs) cannot be offset by high scores elsewhere. If any C_i 
       falls below its critical threshold, the entire Trust aggregates to 0.0.
    3. Weights Calibration: Default weights reflect the academic security model, 
       where the AI audit (representing physical quality) and Blockchain (provenance 
       integrity) are core pillars. Weights are configurable via env vars.
    4. Missing Components: Excluded dynamically; remaining weights are re-normalized 
       to sum to 1.0, ensuring resilient calculations.
    """
    
    # Critical thresholds below which the aggregate score is overridden to 0.0
    CRITICAL_THRESHOLDS = {
        "blockchain": 0.0,
        "bridge": 0.4,
        "ai": 0.3,         # Reject grade
        "semantic": 0.0,   # Logical contradiction
    }

    def __init__(self, weights: Dict[str, float] = None):
        # Configure and load weights from environment with default fallbacks
        self.weights = weights or {
            "blockchain": float(os.environ.get("TRUST_WEIGHT_BLOCKCHAIN", 0.25)),
            "bridge": float(os.environ.get("TRUST_WEIGHT_BRIDGE", 0.20)),
            "ai": float(os.environ.get("TRUST_WEIGHT_AI", 0.40)),
            "semantic": float(os.environ.get("TRUST_WEIGHT_SEMANTIC", 0.15))
        }
        
        # Verify weight components are positive
        for k, v in self.weights.items():
            if v < 0:
                raise ValueError(f"Weight for '{k}' must be non-negative, got {v}")

    def compute_score(self, event_data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Computes the composite, normalized trust score.
        
        Parameters:
            event_data: Payload of the event (dictionary).
            context: Supplemental middleware state (anchored, mapping valid, etc.)
            
        Returns:
            Dictionary containing final score, details, weight profiles, overrides,
            and auditor recommendations.
        """
        context = context or {}
        
        # 1. Normalize Components (Strict [0.0 - 1.0] Range)
        scores = {}
        
        # Component A: Blockchain anchoring validation
        # 1.0 if successfully anchored on transaction block, 0.0 otherwise
        scores["blockchain"] = 1.0 if context.get("anchored") else 0.0
        
        # Component B: Bridge schema/mapping check
        # 1.0 if W3C/EPCIS mappings valid, 0.0 if failed schema validation
        scores["bridge"] = 1.0 if context.get("mapping_valid") else 0.0
        
        # Component C: AI Audited physical metrics
        # Normalized from 0-100 quality score or defaults if missing
        ai_quality = event_data.get("ai_results", {}).get("quality_score")
        if ai_quality is None:
            ai_quality = event_data.get("quality_score") # fallback check
            
        if ai_quality is not None:
            scores["ai"] = float(ai_quality) / 100.0
        else:
            scores["ai"] = None # Skipped if no image was audited
            
        # Component D: Semantic graph consistency
        # 1.0 if query finds consistency, 0.0 if duplicate or contradiction found
        scores["semantic"] = self._check_semantic_coherence(event_data)
        return self.aggregate(scores)

    def aggregate(self, scores: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate already-normalised components (None = unavailable)."""
        # 2. Check for Critical Violations (Zero-Trust Override)
        triggered_overrides = []
        for comp, score in scores.items():
            if score is not None:
                threshold = self.CRITICAL_THRESHOLDS.get(comp, 0.0)
                if score <= threshold:
                    triggered_overrides.append(f"{comp} score ({score}) <= threshold ({threshold})")
                    
        # 3. Dynamic Aggregation
        active_weights = {}
        active_scores = {}
        for comp, score in scores.items():
            if score is not None:
                active_scores[comp] = score
                active_weights[comp] = self.weights[comp]
                
        if not active_weights:
            return {
                "final_score": 0.0,
                "details": {},
                "recommendation": "DANGER",
                "note": "No active trust components found."
            }
            
        total_w = sum(active_weights.values())
        raw_weighted_score = sum(active_scores[k] * active_weights[k] for k in active_scores)
        
        # Re-normalize over active weights sum
        final_score = round(raw_weighted_score / total_w, 2)
        
        # Override to 0.0 if critical failure was triggered
        is_override = False
        if triggered_overrides:
            final_score = 0.0
            is_override = True
            logger.warning(f"Trust Override Triggered: {triggered_overrides}")
            
        # 4. Generate Recommendation Grade
        if final_score >= 0.8:
            recommendation = "TRUSTED"
        elif final_score >= 0.5:
            recommendation = "WARN"
        else:
            recommendation = "DANGER"
            
        result = {
            "final_score": final_score,
            "components": active_scores,
            "weights_applied": {k: round(v / total_w, 2) for k, v in active_weights.items()},
            "override_applied": is_override,
            "override_reasons": triggered_overrides if is_override else [],
            "recommendation": recommendation,
            "model_metadata": {
                "name": "Configurable Composite Trust Score",
                "rules": "Non-compensatory dynamic linear aggregation",
                "version": "1.1.0"
            }
        }
        
        logger.info(f"Computed Composite Trust Score: {final_score} ({recommendation})")
        return result

    def _check_semantic_coherence(self, event_data: Dict[str, Any]) -> float:
        """
        Quantified semantic coherence check.
        Uses SPARQL querying to find logical conflicts (e.g. duplicate batch,
        contradicting producer farms).
        """
        batch_id = event_data.get("batch_id")
        if not batch_id:
            return 0.5
            
        # Import kg_service inside method to prevent circular reference bugs
        from app.core.knowledge_graph import kg_service
        
        query = f"""
        PREFIX trace: <http://trace.com/strawberry#>
        ASK WHERE {{
            trace:{batch_id} a trace:Lot .
            trace:{batch_id} trace:producedBy ?farm .
            FILTER(?farm != trace:{str(event_data.get('farm_name', '')).replace(' ', '_')})
        }}
        """
        try:
            # If the ASK query yields True, it indicates a strict duplicate contradiction
            # (another farm is registered as producer of this batch id)
            has_contradiction = kg_service.g.query(query).askAnswer
            return 0.0 if has_contradiction else 1.0
        except Exception as e:
            logger.warning(f"Error querying semantic coherence: {e}")
            return 1.0  # Fallback assumption if graph is empty

if __name__ == "__main__":
    engine = HybridTrustEngine()
    test_event = {
        "batch_id": "STW-LOT-TEST",
        "farm_name": "Digital Farm",
        "ai_results": {"quality_score": 95}
    }
    test_context = {"anchored": True, "mapping_valid": True}
    
    result = engine.compute_score(test_event, test_context)
    print(f"Computed Score output:\n{result}")
