# run.py
"""
Runner for the World Model Builder service in local developer mode.
This mode simulates sensor data and processes it without needing
external services like Kafka, Docker, or Neo4j.
"""

import sys
import logging
from pathlib import Path

# --- Path Setup ---
# Correctly add the 'src' directory to the Python path so we can import the modules
project_root = Path(__file__).resolve().parent
src_path = project_root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# --- Imports for Mock Services ---
# These are the mock connectors for running without Docker/Kafka/Neo4j
from world_model_builder.connectors.mock_connectors import MockKafkaConnector, MockNeo4jConnector
# These are the services that perform the application logic
from world_model_builder.services.persistence_interface import PersistenceService
from world_model_builder.services.world_graph_updater_service import WorldGraphUpdaterService
from world_model_builder.services.event_consumer_service import EventConsumerService
from world_model_builder.utils.logger_config import setup_logging

def main():
    """
    Initializes and runs the mock services.
    """
    # 1. Configure logging to see output in the console
    setup_logging(level=logging.INFO)
    logger = logging.getLogger(__name__)
    logger.info("Starting World Model Builder in Local Developer Mode...")

    try:
        # 2. Initialize the mock connectors which simulate Kafka and Neo4j
        mock_kafka = MockKafkaConnector()
        mock_db = MockNeo4jConnector()
        mock_db.connect()

        # 3. Wire up the services with the mock connectors
        # The PersistenceService will use the in-memory mock database
        persistence_service = PersistenceService(connector=mock_db)
        # The UpdaterService contains the logic for what to do with a message
        updater_service = WorldGraphUpdaterService(persistence=persistence_service)
        # The EventConsumerService ties the data source (mock_kafka) to the processor (updater_service)
        consumer_service = EventConsumerService(
            source=mock_kafka,
            processor=updater_service,
            topic="mock_sensor_data" # Topic name for the mock consumer
        )

        # 4. Start the mock event consumer.
        # This will begin a loop of generating and processing fake sensor data.
        logger.info("Starting mock event consumer. Press Ctrl+C to stop.")
        consumer_service.start()

    except KeyboardInterrupt:
        logger.info("\nUser interrupted. Shutting down...")
    except Exception as e:
        logger.exception(f"An unexpected error occurred: {e}")
    finally:
        logger.info("Local developer mode stopped.")


if __name__ == "__main__":
    main()
