# ingestion/world_model_builder/services/event_consumer_service.py
"""
Service for consuming events from a message broker like Kafka.
"""
import logging

logger = logging.getLogger(__name__)


class EventConsumerService:
    """Consumes events and passes them to a processor."""

    def __init__(self, source, processor, topic="sensor_data"):
        """
        Args:
            source: Event bus connector implementing EventBusInterface
            processor: Object that processes incoming messages
            topic: Kafka topic to subscribe to
        """
        self.source = source
        self.processor = processor
        self.topic = topic

        logger.info("EventConsumerService initialized.")

    def start(self):
        """Starts the event consumption loop."""

        logger.info("EventConsumerService starting event loop.")

        try:
            # Register handler for incoming messages
            self.source.subscribe(self.topic, self.processor.process_message)

            logger.info(f"Subscribed to topic: {self.topic}")

            # Start message polling loop
            self.source.start_consuming()

        except Exception as e:
            logger.error(f"Error in event consumption loop: {e}", exc_info=True)
            raise

    def stop(self):
        """Stops the consumer loop."""

        logger.info("Stopping EventConsumerService")

        try:
            self.source.stop_consuming()
        except Exception as e:
            logger.error(f"Error stopping consumer: {e}", exc_info=True)