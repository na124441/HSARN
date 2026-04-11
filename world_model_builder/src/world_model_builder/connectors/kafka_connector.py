# ingestion/world_model_builder/connectors/kafka_connector.py
"""Kafka implementation of the EventBusInterface."""

import logging
import json
from typing import Callable, Any, Dict, Optional
from confluent_kafka import Consumer, Producer, KafkaException, Message, KafkaError


from .event_bus_interface import EventBusInterface

logger = logging.getLogger(__name__)


class KafkaConnector(EventBusInterface):
    """
    Connector for interacting with Apache Kafka.
    """

    def __init__(self, bootstrap_servers: str, topics: list, group_id: str):
        """
        Initializes the Kafka connector.

        Args:
            bootstrap_servers: Comma-separated list of Kafka brokers.
            topics: A list of topics to subscribe to.
            group_id: Consumer group ID.
        """
        self._bootstrap_servers = bootstrap_servers
        self._topics = topics
        self._group_id = group_id
        self._consumer: Optional[Consumer] = None
        self._producer: Optional[Producer] = None
        self._handler: Optional[Callable[[Any], None]] = None
        self._running = False

    def connect(self):
        """Establishes connections to Kafka (consumer and producer)."""
        try:
            # Consumer config
            consumer_conf = {
                'bootstrap.servers': self._bootstrap_servers,
                'group.id': self._group_id,
                'auto.offset.reset': 'earliest',  # Or 'latest'
                'enable.auto.commit': True,
                'logger': logger
            }
            self._consumer = Consumer(consumer_conf)

            # Producer config
            producer_conf = {
                'bootstrap.servers': self._bootstrap_servers,
                'logger': logger
            }
            self._producer = Producer(producer_conf)

            logger.info(f"Connected to Kafka brokers at {self._bootstrap_servers}")

        except KafkaException as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            raise

    def disconnect(self):
        """Closes connections to Kafka."""
        if self._consumer:
            self._consumer.close()
            logger.info("Kafka consumer closed.")
        if self._producer:
            # Wait for any outstanding messages to be delivered
            self._producer.flush()
            logger.info("Kafka producer flushed and closed.")

    def subscribe(self, topic: str, handler: Callable[[Any], None]):
        """
        Subscribes to a topic to receive messages.
        In this implementation, we only support a single handler for all topics.
        The topic argument is ignored.
        """
        if self._handler is not None and self._handler != handler:
            logger.warning("Overwriting existing message handler.")
        self._handler = handler
        logger.debug(f"Registered handler for topics: {self._topics}")

    def _delivery_report(self, err: KafkaException, msg: Message):
        """ Callback for message delivery reports. """
        if err is not None:
            logger.warning(f'Message delivery failed for topic {msg.topic()}: {err}')
        else:
            logger.debug(f'Message delivered to {msg.topic()} [{msg.partition()}]')

    def publish(self, topic: str, message: Any):
        """Publishes a message to a topic."""
        if not self._producer:
            logger.error("Cannot publish, Kafka producer not initialized.")
            return

        try:
            # Serialize message to JSON string
            message_str = json.dumps(message) if not isinstance(message, str) else message
            self._producer.produce(topic, message_str.encode('utf-8'), callback=self._delivery_report)
            # Trigger any available delivery report callbacks from previous produce() calls
            self._producer.poll(0)
            logger.debug(f"Published message to topic '{topic}'")
        except KafkaException as e:
            logger.error(f"Error publishing message to topic '{topic}': {e}")

    def start_consuming(self):
        """
        Starts the consumer loop, processing messages with the provided handler.
        This method blocks until the consumer is stopped.
        """
        if not self._consumer:
            logger.error("Cannot start consuming: consumer not initialized.")
            return
        if not self._handler:
            logger.error("Cannot start consuming: no handler has been subscribed via subscribe().")
            return

        self._consumer.subscribe(self._topics)
        logger.info(f"Subscribed to topics: {self._topics}")

        self._running = True
        try:
            while self._running:
                msg = self._consumer.poll(timeout=1.0)  # Poll every second
                if msg is None:
                    continue
                if msg.error():
                    # Skip informational messages like 'Broker: No more messages'
                    if msg.error().code() != KafkaError._PARTITION_EOF:
                        logger.error(f"Consumer error: {msg.error()}")
                    continue

                try:
                    # Deserialize message value from bytes to string then to object
                    payload_str = msg.value().decode('utf-8')
                    payload_obj = json.loads(payload_str)
                    self._handler(payload_obj)
                except (json.JSONDecodeError, UnicodeDecodeError) as e:
                    logger.error(f"Error decoding message from topic '{msg.topic()}': {e}", exc_info=True)

        except KeyboardInterrupt:
            logger.info("Stopping Kafka consumer...")
        finally:
            self.stop_consuming()

    def stop_consuming(self):
        """Stops the loop listening for messages."""
        self._running = False
        logger.info("Kafka consumer stopped.")
