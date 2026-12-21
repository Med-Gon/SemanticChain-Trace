import hashlib
import json
import datetime

class CredentialService:
    """
    F4: Système de Preuves Vérifiables (W3C VC)
    Gère le cycle de vie des Verifiable Credentials et Presentations.
    """
    def __init__(self):
        # Mocking an issuer DID (Decentralized Identifier)
        self.issuer_did = "did:semanticchain:admin-morocco"

    def create_composite_vc(self, harvest_data: dict, ai_report: dict, trust_score: float):
        """
        F4.1 & F4.3: Création de VCs composites contenant : résultat AI, score de confiance, preuves.
        """
        # Assemblage des preuves contextuelles (F4.3)
        composite_subject = {
            "id": f"did:strawberry:{harvest_data.get('batch_id')}",
            "batch_metadata": harvest_data,
            "ai_audit": ai_report,
            "trust_metrics": {
                "score": trust_score,
                "engine": "SemanticChain-HybridTrust-v1"
            },
            "provenance": "Certified Moroccan Farm"
        }

        # Structure du Verifiable Credential (F4.1)
        vc = {
            "@context": [
                "https://www.w3.org/2018/credentials/v1",
                "http://semanticchain-trace.com/ontology/strawberry#"
            ],
            "id": f"urn:uuid:{hashlib.sha256(json.dumps(composite_subject).encode()).hexdigest()[:12]}",
            "type": ["VerifiableCredential", "StrawberryTraceabilityCredential"],
            "issuer": self.issuer_did,
            "issuanceDate": datetime.datetime.now().isoformat() + "Z",
            "credentialSubject": composite_subject,
            "proof": self.generate_proof(json.dumps(composite_subject))
        }
        return vc

    def anchor_vc(self, vc: dict, blockchain_service):
        """
        F4.2: Hachage et ancrage des VCs sur la blockchain.
        """
        vc_id = vc['id']
        vc_hash = hashlib.sha256(json.dumps(vc).encode()).hexdigest()
        
        # Ancrage (F4.2)
        block = blockchain_service.add_block({
            "action": "ANCHOR_VC",
            "vc_id": vc_id,
            "vc_hash": vc_hash,
            "timestamp": datetime.datetime.now().isoformat()
        })
        return block.hash

    def verify_vc(self, vc: dict) -> bool:
        """
        F4.4: API to verify VC authenticity.
        
        Currently runs a hash-based integrity check (simulating DID/Ed25519 verification).
        In target production deployments page, this verifies the signatures against issuer DID
        public keys listed in the DID Documents.
        """
        if "proof" not in vc:
            return False
            
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(
            "DID cryptographic signature verification is running in INTEGRITY-ONLY fallback mode "
            "(SHA-256 match). Real did:key verification requires DIDKit/uniresolver bindings."
        )
        
        actual_subject_hash = hashlib.sha256(json.dumps(vc["credentialSubject"]).encode()).hexdigest()
        expected_hash_in_proof = vc["proof"]["jws"].split("..")[-1]
        
        return actual_subject_hash[:40] == expected_hash_in_proof[:40]

    def create_verifiable_presentation(self, vcs: list):
        """
        F4.5: Génération de Verifiable Presentations (VP) pour les tiers.
        """
        vp = {
            "@context": ["https://www.w3.org/2018/credentials/v1"],
            "type": ["VerifiablePresentation"],
            "verifiableCredential": vcs,
            "id": f"urn:vp:{hashlib.sha256(str(vcs).encode()).hexdigest()[:10]}",
            "holder": "did:semanticchain:customs-office"
        }
        return vp

    def generate_proof(self, data: str):
        """Standard W3C Proof (Simulé)"""
        msg_hash = hashlib.sha256(data.encode()).hexdigest()
        return {
            "type": "Ed25519Signature2018",
            "created": datetime.datetime.now().isoformat() + "Z",
            "proofPurpose": "assertionMethod",
            "verificationMethod": f"{self.issuer_did}#keys-1",
            "jws": f"eyJhbGciOiJFZERTQSIsImI2NCI6ZmFsc2UsImNyaXQiOlsiYjY0Il19..{msg_hash}"
        }

credential_service = CredentialService()
