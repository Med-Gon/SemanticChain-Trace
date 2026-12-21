import logging
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BlockchainSignatureValidator:
    """
    F1.5: Blockchain Signature Validator
    Vérification de l'intégrité et des signatures cryptographiques.
    """
    
    @staticmethod
    def verify_signature(address: str, message: str, signature: str) -> bool:
        """
        Vérifie qu'un message a bien été signé par l'adresse spécifiée.
        Utilise le standard Ethereum (EIP-191).
        """
        try:
            # Formatage du message pour le standard Ethereum
            message_hash = encode_defunct(text=message)
            # Récupération de l'adresse du signataire
            recovered_address = Account.recover_message(message_hash, signature=signature)
            
            is_valid = recovered_address.lower() == address.lower()
            if is_valid:
                logger.info(f"Signature validée pour l'adresse: {address}")
            else:
                logger.warning(f"Signature invalide - Attendu: {address}, Reçu: {recovered_address}")
            
            return is_valid
        except Exception as e:
            logger.error(f"Erreur lors de la vérification de signature: {e}")
            return False

    @staticmethod
    def verify_event_integrity(event_data: dict, expected_hash: str) -> bool:
        """
        Vérifie l'intégrité des données d'un événement par hachage.
        """
        # On trie les clés pour avoir un hash déterministe
        data_str = json.dumps(event_data, sort_keys=True)
        actual_hash = Web3.keccak(text=data_str).hex()
        
        return actual_hash == expected_hash

if __name__ == "__main__":
    # Test rapide
    # 1. Création d'un compte de test
    acct = Account.create()
    msg = "Test d'intégrité SemanticChain"
    
    # 2. Signature
    signed_msg = Account.sign_message(encode_defunct(text=msg), private_key=acct.key)
    
    # 3. Vérification
    validator = BlockchainSignatureValidator()
    print(f"Vérification signature: {validator.verify_signature(acct.address, msg, signed_msg.signature.hex())}")
