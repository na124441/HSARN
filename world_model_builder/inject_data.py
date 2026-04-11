# inject_data.py
import json
import os
import time
import logging
from confluent_kafka import Producer

# --- Configuration ---
KAFKA_CONFIG = {
    'bootstrap.servers': 'localhost:9092'
}
KAFKA_TOPIC = 'sensor_data'
# Path to the JSON file, assuming this script is in the world_model_builder directory
JSON_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'sensor_data.json')

# --- Basic Logging ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def delivery_report(err, msg):
    """ Called once for each message produced to indicate delivery result. """
    if err is not None:
        logger.error(f'Message delivery failed: {err}')
    else:
        logger.debug(f'Message delivered to {msg.topic()} [{msg.partition()}]')

def main():
    """
    Reads sensor data from a JSON file and publishes it to a Kafka topic.
    """
    if not os.path.exists(JSON_FILE_PATH):
        logger.error(f"Data file not found at '{JSON_FILE_PATH}'. Please ensure the file exists.")
        return

    try:
        with open(JSON_FILE_PATH, 'r') as f:
            sensor_data = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        logger.error(f"Failed to read or parse JSON file: {e}")
        return

    if not isinstance(sensor_data, list) or not sensor_data:
        logger.warning("JSON file is empty or not a list of records. Nothing to publish.")
        return

    producer = Producer(KAFKA_CONFIG)
    logger.info(f"Connected to Kafka at {KAFKA_CONFIG['bootstrap.servers']}.")
    logger.info(f"Found {len(sensor_data)} records in '{os.path.basename(JSON_FILE_PATH)}' to publish to topic '{KAFKA_TOPIC}'.")

    for i, record in enumerate(sensor_data):
        try:
            message_value = json.dumps(record).encode('utf-8')
            producer.produce(KAFKA_TOPIC, value=message_value, callback=delivery_report)
            logger.info(f"Published record {i+1}/{len(sensor_data)}: {record['sensor_id']}")
        except Exception as e:
            logger.error(f"Failed to produce message: {record}. Error: {e}")
        producer.poll(0) # Trigger delivery report callbacks

    logger.info("Flushing all messages...")
    producer.flush(timeout=10)
    logger.info("Data injection complete.")

if __name__ == "__main__":
    main()