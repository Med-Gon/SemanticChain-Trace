import hashlib
import json
import datetime

class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }

class BlockchainService:
    def __init__(self):
        # Initialisation avec un bloc Genèse (le tout premier bloc de la chaîne)
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, datetime.datetime.now().isoformat(), "Genesis Block - SemanticChain Origin", "0")

    def add_block(self, data):
        """
        Ajoute un nouveau bloc contenant les données de traçabilité (VC hash).
        """
        previous_block = self.chain[-1]
        new_block = Block(
            len(self.chain),
            datetime.datetime.now().isoformat(),
            data,
            previous_block.hash
        )
        self.chain.append(new_block)
        return new_block

    def get_chain(self):
        return [block.to_dict() for block in self.chain]

# Singleton pour l'application
blockchain_service = BlockchainService()
