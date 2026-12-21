"""Ed25519 Data Integrity proofs for Verifiable Credentials.

Follows the procedure of the W3C "eddsa-jcs-2022" cryptosuite
(VC Data Integrity EdDSA Cryptosuites v1.0):
    hashData   = SHA-256(JCS(proofConfig)) || SHA-256(JCS(document))
    proofValue = multibase-base58btc(Ed25519.sign(hashData))
The issuer is identified by a did:key built from its Ed25519 public key,
so any party can resolve the key from the DID itself.

JCS (RFC 8785) is implemented with sorted keys and compact separators.
This matches RFC 8785 for strings, integers, booleans, null and the
finite decimal floats the middleware emits; it is not a general JCS
implementation for every IEEE-754 edge case.
"""
from __future__ import annotations

import copy
import datetime as _dt
import hashlib
import json

from nacl.exceptions import BadSignatureError
from nacl.signing import SigningKey, VerifyKey

_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_ED25519_PUB_MULTICODEC = b"\xed\x01"


def b58encode(data: bytes) -> str:
    n = int.from_bytes(data, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = _B58[r] + out
    pad = len(data) - len(data.lstrip(b"\x00"))
    return "1" * pad + out


def b58decode(s: str) -> bytes:
    n = 0
    for ch in s:
        n = n * 58 + _B58.index(ch)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    pad = len(s) - len(s.lstrip("1"))
    return b"\x00" * pad + raw


def _jcs_numbers(obj):
    """RFC 8785 serialises numbers like ECMAScript: integral floats lose
    the fractional part (1.0 -> 1). Python's repr already gives the
    shortest round-trip form for the other finite floats we emit."""
    if isinstance(obj, bool) or obj is None:
        return obj
    if isinstance(obj, float):
        if obj != obj or obj in (float("inf"), float("-inf")):
            raise ValueError("non-finite number")
        if obj.is_integer() and abs(obj) < 1e21:
            return int(obj)
        return obj
    if isinstance(obj, dict):
        return {k: _jcs_numbers(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jcs_numbers(v) for v in obj]
    return obj


def jcs(obj) -> bytes:
    obj = _jcs_numbers(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def did_key_from_public(pub: bytes) -> str:
    return "did:key:z" + b58encode(_ED25519_PUB_MULTICODEC + pub)


def public_from_did_key(did: str) -> bytes:
    did = did.split("#")[0]
    if not did.startswith("did:key:z"):
        raise ValueError("unsupported DID method")
    raw = b58decode(did[len("did:key:z"):])
    if raw[:2] != _ED25519_PUB_MULTICODEC:
        raise ValueError("not an Ed25519 did:key")
    return raw[2:]


class Ed25519Issuer:
    def __init__(self, seed: bytes | None = None):
        self._sk = SigningKey(seed) if seed else SigningKey.generate()
        pub = bytes(self._sk.verify_key)
        self.did = did_key_from_public(pub)
        self.verification_method = f"{self.did}#{self.did.split(':')[-1]}"

    def sign(self, document: dict, created: str | None = None) -> dict:
        doc = copy.deepcopy(document)
        doc.pop("proof", None)
        proof_cfg = {
            "type": "DataIntegrityProof",
            "cryptosuite": "eddsa-jcs-2022",
            "created": created or _dt.datetime.now(_dt.timezone.utc)
            .replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "verificationMethod": self.verification_method,
            "proofPurpose": "assertionMethod",
        }
        if "@context" in doc:
            proof_cfg["@context"] = doc["@context"]
        hash_data = hashlib.sha256(jcs(proof_cfg)).digest() + \
            hashlib.sha256(jcs(doc)).digest()
        sig = self._sk.sign(hash_data).signature
        proof = dict(proof_cfg)  # spec keeps proof.@context
        proof["proofValue"] = "z" + b58encode(sig)
        doc["proof"] = proof
        return doc


def verify(secured: dict) -> tuple[bool, str]:
    """Verify an eddsa-jcs-2022 proof. Returns (ok, reason)."""
    proof = secured.get("proof")
    if not isinstance(proof, dict):
        return False, "no proof"
    if proof.get("type") != "DataIntegrityProof" or \
            proof.get("cryptosuite") != "eddsa-jcs-2022":
        return False, "unsupported proof type"
    doc = copy.deepcopy(secured)
    doc.pop("proof")
    proof_cfg = {k: v for k, v in proof.items() if k != "proofValue"}
    if "@context" in proof_cfg:
        pc = proof_cfg["@context"] if isinstance(proof_cfg["@context"], list) \
            else [proof_cfg["@context"]]
        dc = doc.get("@context", [])
        dc = dc if isinstance(dc, list) else [dc]
        if dc[:len(pc)] != pc:
            return False, "document context does not start with proof context"
        doc["@context"] = proof_cfg["@context"]
    hash_data = hashlib.sha256(jcs(proof_cfg)).digest() + \
        hashlib.sha256(jcs(doc)).digest()
    try:
        pub = public_from_did_key(proof["verificationMethod"])
        if not str(doc.get("issuer", "")).startswith(
                proof["verificationMethod"].split("#")[0]):
            return False, "issuer does not control verification method"
        VerifyKey(pub).verify(hash_data, b58decode(proof["proofValue"][1:]))
        return True, "verified"
    except BadSignatureError:
        return False, "bad signature"
    except Exception as exc:  # malformed key or proof value
        return False, f"malformed: {exc}"
