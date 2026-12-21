import time
import json
import logging
from web3 import Web3
from typing import Callable, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BlockchainListener:
    """
    F1.1: Blockchain Listener
    Écoute en temps réel les événements de la blockchain via Web3.py.
    """
    def __init__(self, provider_url: str, contract_address: str = None, contract_abi: str = None):
        if provider_url.startswith("ws"):
            self.w3 = Web3(Web3.WebsocketProvider(provider_url))
        else:
            self.w3 = Web3(Web3.HTTPProvider(provider_url))
            
        import os
        allow_mock = os.environ.get("ALLOW_BLOCKCHAIN_MOCK", "true").lower() == "true"
        
        if not self.w3.is_connected():
            logger.error(f"Failed to connect to blockchain at {provider_url}")
            if allow_mock:
                logger.warning("ALLOW_BLOCKCHAIN_MOCK is enabled. Falling back to local event simulation.")
                self.mock_mode = True
            else:
                raise ConnectionError(
                    f"Could not connect to Ethereum provider at {provider_url} and ALLOW_BLOCKCHAIN_MOCK is false."
                )
        else:
            self.mock_mode = False
            logger.info(f"Connected to blockchain at {provider_url}")

        self.contract_address = Web3.to_checksum_address(contract_address) if contract_address else None
        self.contract_abi = json.loads(contract_abi) if contract_abi else None
        self.contract = None
        
        if self.contract_address and self.contract_abi:
            self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.contract_abi)

    def listen_events(self, event_name: str, callback: Callable[[Any], None], poll_interval: int = 2):
        """
        Polls for new events from the blockchain.
        """
        if self.mock_mode:
            logger.warning("Mock Mode: Simulation of blockchain events...")
            self._simulate_events(event_name, callback)
            return

        if not self.contract:
            logger.error("No contract configured for listening.")
            return

        logger.info(f"Starting real-time listener for event: {event_name}")
        event_filter = self.contract.events[event_name].create_filter(fromBlock='latest')
        
        try:
            while True:
                for event in event_filter.get_new_entries():
                    logger.info(f"New event detected: {event}")
                    callback(event)
                time.sleep(poll_interval)
        except Exception as e:
            logger.error(f"Error in blockchain listener: {e}")

    def _simulate_events(self, event_name: str, callback: Callable[[Any], None]):
        """Simulation for testing without a real node"""
        counter = 0
        while True:
            mock_event = {
                "event": event_name,
                "args": {
                    "batch_id": f"STW-SIM-{counter}",
                    "farm_name": "Digital Farm",
                    "region": "Rabat-Salé",
                    "timestamp": int(time.time())
                },
                "blockNumber": 1000 + counter,
                "transactionHash": f"0x{counter:064}"
            }
            logger.info(f"SIMULATED Event: {event_name}")
            callback(mock_event)
            counter += 1
            time.sleep(10) # Wait 10 seconds between simulated events

if __name__ == "__main__":
    # Test execution
    # For testing, we use a mock provider or let it failover to mock_mode
    listener = BlockchainListener("http://127.0.0.1:8545")
    
    def my_callback(event):
        print(f"Callback received event: {json.dumps(event, indent=2)}")
        
    # listener.listen_events("HarvestEvent", my_callback)
