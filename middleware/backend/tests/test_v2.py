import copy

from app.bridge.mapper_v2 import map_harvest, validate
from app.bridge.pipeline_v2 import SemanticBridgePipeline
from app.core.ledger import HashChainLedger
from app.core.signing import Ed25519Issuer, jcs, public_from_did_key, verify

REC = {"batch_id": "LOT-T1", "farm_name": "Coop Larache", "region": "Larache",
       "variety": "Festival", "brix": 7.8}
NOW = "2026-12-18T10:00:00Z"


def test_jcs_integral_float_and_key_order():
    assert jcs({"b": 1.0, "a": 0.5}) == b'{"a":0.5,"b":1}'


def test_did_key_roundtrip():
    iss = Ed25519Issuer(seed=b"\x01" * 32)
    assert iss.did.startswith("did:key:z6Mk")
    assert len(public_from_did_key(iss.did)) == 32


def test_sign_verify_and_tamper():
    iss = Ed25519Issuer(seed=b"\x02" * 32)
    vc = iss.sign({"@context": ["https://www.w3.org/ns/credentials/v2"],
                   "type": ["VerifiableCredential"], "issuer": iss.did,
                   "credentialSubject": {"id": "urn:x", "score": 0.9}})
    assert verify(vc) == (True, "verified")
    bad = copy.deepcopy(vc)
    bad["credentialSubject"]["score"] = 0.1
    assert verify(bad)[0] is False


def test_issuer_must_control_key():
    a, b = Ed25519Issuer(seed=b"\x03" * 32), Ed25519Issuer(seed=b"\x04" * 32)
    vc = b.sign({"issuer": a.did, "credentialSubject": {"id": "urn:y"}})
    assert verify(vc)[0] is False


def test_shacl_accepts_valid_and_rejects_invalid():
    assert validate(map_harvest(REC, NOW))[0] is True
    assert validate(map_harvest(dict(REC, farm_name=""), NOW))[0] is False
    assert validate(map_harvest(dict(REC, brix=45.0), NOW))[0] is False


def test_pipeline_anchors_before_scoring():
    p = SemanticBridgePipeline(HashChainLedger())
    r = p.process(REC)
    assert r["anchored"] and r["trust"]["final_score"] == 1.0
    assert verify(r["vc"])[0] is True


def test_pipeline_vetoes():
    p = SemanticBridgePipeline(HashChainLedger())
    p.process(REC)
    dup = p.process(dict(REC, farm_name="Other Farm"))
    assert dup["trust"]["final_score"] == 0.0
    down = p.process(dict(REC, batch_id="LOT-T2"), ledger_up=False)
    assert down["trust"]["final_score"] == 0.0 and not down["anchored"]
