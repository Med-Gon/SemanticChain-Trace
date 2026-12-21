import json
import logging
from confluent_kafka import Producer, Consumer, KafkaError
from typing import Callable, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EventOrchestrator:
    """
    F1.3: Event Orchestrator
    Gère la file d'attente des événements via Apache Kafka.
    """
    def __init__(self, bootstrap_servers: str = "localhost:9092"):
        self.conf = {
            'bootstrap.servers': bootstrap_servers,
            'client.id': 'semantic-bridge-orchestrator',
            'socket.timeout.ms': 1000,
            'message.timeout.ms': 1000
        }
        import os
        allow_mock = os.environ.get("ALLOW_KAFKA_MOCK", "true").lower() == "true"
        
        try:
            self.producer = Producer(self.conf)
            # Check connection by requesting metadata
            self.producer.list_topics(timeout=1.0)
            self.mock_mode = False
            logger.info("Kafka Producer initialized successfully.")
        except Exception as e:
            logger.error(f"Kafka connection failed: {e}")
            if allow_mock:
                logger.warning("ALLOW_KAFKA_MOCK is enabled. Falling back to local/synchronous event simulation.")
                self.mock_mode = True
                self.producer = None
            else:
                raise ConnectionError(
                    f"Could not connect to Kafka bootstrap servers at {bootstrap_servers} and ALLOW_KAFKA_MOCK is false."
                )

    def publish_event(self, topic: str, data: Any):
        """
        Publie un événement dans un topic Kafka.
        """
        if self.mock_mode:
            logger.info(f"MOCK KAFKA [Topic: {topic}]: {json.dumps(data)}")
            return True

        def delivery_report(err, msg):
            if err is not None:
                logger.error(f"Message delivery failed: {err}")
            else:
                logger.info(f"Message delivered to {msg.topic()} [{msg.partition()}]")

        self.producer.produce(topic, json.dumps(data).encode('utf-8'), callback=delivery_report)
        self.producer.flush()
        return True

    def consume_events(self, topic: str, group_id: str, callback: Callable[[Any], None]):
        """
        Consomme les événements d'un topic Kafka.
        """
        if self.mock_mode:
            logger.warning("Mock Mode: Consumer not available in simulation.")
            return

        conf = self.conf.copy()
        conf['group.id'] = group_id
        conf['auto.offset.reset'] = 'earliest'

        consumer = Consumer(conf)
        consumer.subscribe([topic])

        try:
            while True:
                msg = consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        logger.error(f"Consumer error: {msg.error()}")
                        break

                data = json.loads(msg.value().decode('utf-8'))
                logger.info(f"Event received from Kafka: {data}")
                callback(data)
        except KeyboardInterrupt:
            pass
        finally:
            consumer.close()

if __name__ == "__main__":
    orchestrator = EventOrchestrator()
    orchestrator.publish_event("trace-events", {"type": "harvest", "id": "123"})
