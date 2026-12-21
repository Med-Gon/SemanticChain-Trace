import pytest
from app.bridge.trust_engine import HybridTrustEngine

def test_trust_engine_standard_computation():
    engine = HybridTrustEngine({
        "blockchain": 0.25,
        "bridge": 0.25,
        "ai": 0.25,
        "semantic": 0.25
    })
    
    event_data = {
        "batch_id": "STW-001",
        "ai_results": {"quality_score": 80.0} # AI yields 0.8
    }
    context = {
        "anchored": True,       # 1.0
        "mapping_valid": True,  # 1.0
    }
    
    # Semantic coherence defaults to 1.0 if ASK contains no contradiction
    result = engine.compute_score(event_data, context)
    
    # (1.0*0.25 + 1.0*0.25 + 0.8*0.25 + 1.0*0.25) / 1.0 = 0.95
    assert result["final_score"] == 0.95
    assert result["override_applied"] is False
    assert result["recommendation"] == "TRUSTED"

def test_trust_engine_zero_trust_override():
    engine = HybridTrustEngine({
        "blockchain": 0.25,
        "bridge": 0.25,
        "ai": 0.25,
        "semantic": 0.25
    })
    
    # Scenario: Critical defect detected (AI score falls to 20%)
    event_data = {
        "batch_id": "STW_CRITICAL",
        "ai_results": {"quality_score": 20.0} # 0.2 (< 0.3 threshold)
    }
    context = {
        "anchored": True,
        "mapping_valid": True,
    }
    
    result = engine.compute_score(event_data, context)
    
    # Overriden completely to 0.0 despite high blockchain score
    assert result["final_score"] == 0.0
    assert result["override_applied"] is True
    assert "ai score (0.2) <= threshold (0.3)" in result["override_reasons"]
    assert result["recommendation"] == "DANGER"

def test_trust_engine_missing_component_renormalization():
    engine = HybridTrustEngine({
        "blockchain": 0.40,
        "bridge": 0.30,
        "ai": 0.30,
        "semantic": 0.0  # ignored for this check
    })
    
    # Scenario: No AI image uploaded. Component "ai" yields None
    event_data = {
        "batch_id": "STW_NO_IMAGE",
        "ai_results": {} # empty/None
    }
    context = {
        "anchored": True,       # 1.0 (weight 0.4)
        "mapping_valid": True,  # 1.0 (weight 0.3)
    }
    
    result = engine.compute_score(event_data, context)
    
    # Components should only verify blockchain, bridge, and semantic
    assert "ai" not in result["components"]
    
    # Dynamic re-normalization: blockchain weight: 0.4/(0.4+0.3+0.0) = 0.57
    # bridge weight: 0.3/0.7 = 0.43
    # semantic weight: 0.0
    assert result["weights_applied"]["blockchain"] == 0.57
    assert result["weights_applied"]["bridge"] == 0.43
    assert result["final_score"] == 1.0  # Sum of both hits 1.0
