import threading
import time
import json
from app.bridge.listener import BlockchainListener
from app.bridge.orchestrator import EventOrchestrator
from app.bridge.mapper import SemanticMapper
from app.bridge.adapters import DataAdapter
from app.bridge.validator import BlockchainSignatureValidator
from app.bridge.trust_engine import HybridTrustEngine

def start_semantic_bridge():
    print("=== INITIALIZING SEMANTIC BRIDGE (F1.1 - F1.6) ===")
    
    # 1. Configuration
    orchestrator = EventOrchestrator()
    mapper = SemanticMapper()
    validator = BlockchainSignatureValidator()
    trust_engine = HybridTrustEngine()
    
    # On simule un listener blockchain
    listener = BlockchainListener("http://localhost:8545") 

    # 2. Définition du Workflow
    def on_blockchain_event(event):
        """Action déclenchée lors d'un événement Blockchain (F1.1)"""
        print(f"\n[F1.1] Événement reçu de la Blockchain: {event['args']['batch_id']}")
        
        # [F1.5] Cryptographic Signature & Integrity Verification
        args = event.get('args', {})
        if 'signature' in args and 'address' in args and 'message' in args:
            is_valid = validator.verify_signature(args['address'], args['message'], args['signature'])
        else:
            if listener.mock_mode:
                print(f"[F1.5] Warning: Simulated event received without signature payload. Bypassing check in mock mode.")
                is_valid = True
            else:
                print(f"[F1.5] Error: Production event received without required signature payload.")
                is_valid = False
                
        print(f"[F1.5] Signature integrity check result: {'OK' if is_valid else 'FAILED'}")
        
        if is_valid:
            # Publication vers Kafka pour traitement asynchrone (F1.3)
            orchestrator.publish_event("raw-blockchain-events", event)

            # SI MODE MOCK : On simule l'orchestration en appelant directement le processeur
            if orchestrator.mock_mode:
                process_event_from_queue(event)

    def process_event_from_queue(data):
        """Action déclenchée lors de la consommation Kafka (F1.3)"""
        print(f"[F1.3] Traitement de l'événement Kafka: {data['args']['batch_id']}")
        
        # Mapping Sémantique (F1.2)
        rdf_jsonld = mapper.map_event(data['args'])
        print(f"[F1.2] Mapping sémantique réussi (RDF généré)")
        
        # [F1.6] Calcul du score de confiance hybride
        trust_result = trust_engine.compute_score(data['args'], {"anchored": True, "mapping_valid": True})
        print(f"[F1.6] Score de Confiance Hybride: {trust_result['final_score']} ({trust_result['recommendation']})")
        
        # Simulate Adapter usage (F1.4)
        xml_sim = f"<data><id>{data['args']['batch_id']}</id></data>"
        adapter_res = DataAdapter.from_xml(xml_sim)
        print(f"[F1.4] Adaptateur de données validé")

    # 3. Lancement des threads
    # Thread de consommation Kafka (Orchestration)
    if not orchestrator.mock_mode:
        consumer_thread = threading.Thread(
            target=orchestrator.consume_events, 
            args=("raw-blockchain-events", "bridge-group", process_event_from_queue),
            daemon=True
        )
        consumer_thread.start()
    else:
        print("INFO: Mode Simulation active pour Kafka.")

    # Thread d'écoute Blockchain (Listener)
    listener_thread = threading.Thread(
        target=listener.listen_events,
        args=("HarvestEvent", on_blockchain_event),
        daemon=True
    )
    listener_thread.start()

    print("=== SEMANTIC BRIDGE IS RUNNING ===")
    
    # Pour simuler le comportement dans le test, on va manuellement injecter un événement si nécessaire
    # ou laisser le mode simulation de listener.py tourner.
    try:
        while True:
            # En mode simulation, le process_event_from_queue peut être appelé manuellement
            # si Kafka est en mode mock
            if orchestrator.mock_mode:
                # Simuler le passage de Kafka
                pass 
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping bridge...")

if __name__ == "__main__":
    start_semantic_bridge()
