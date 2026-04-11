"""
Mock connectors for running without external infrastructure (Kafka/Neo4j).
Useful for development and testing.
"""
import logging
import asyncio
import json
import random
import time
from datetime import datetime
from typing import Callable, Any

from world_model_builder.models.world_graph import WorldGraph
from world_model_builder.models.node import WorldNode
from world_model_builder.connectors.persistence_interface import PersistenceInterface

logger = logging.getLogger(__name__)

class MockKafkaConnector:
    """Simulates a Kafka consumer by generating random events."""
    
    def __init__(self):
        self._handler = None
        self._running = False
        
    def connect(self):
        logger.info("[MOCK] Connected to Mock Kafka.")

    def close(self):
        logger.info("[MOCK] Mock Kafka closed.")

    def subscribe(self, topic: str, handler: Callable[[Any], None]):
        """Registers the handler."""
        self._handler = handler
        logger.info(f"[MOCK] Subscribed to mock topic: {topic}")

    def start_consuming(self):
        """Generates fake data in a loop."""
        self._running = True
        logger.info("[MOCK] Starting to generate fake sensor data...")
        
        # In a real sync app we might block here, but we'll simulate a loop
        try:
            while self._running:
                if self._handler:
                    # Create a fake sensor message
                    fake_msg = {
                        "sensor_id": f"MOCK-SENSOR-{random.randint(1, 5)}",
                        "sensor_type": random.choice(["thermal", "seismic", "radiation"]),
                        "value": round(random.uniform(0, 100), 2),
                        "timestamp_utc": datetime.utcnow().isoformat()
                    }
                    
                    # Call the handler directly
                    logger.debug(f"[MOCK] Received message: {fake_msg}")
                    self._handler(fake_msg)
                
                # Sleep to simulate message arrival delay
                time.sleep(3) 
        except KeyboardInterrupt:
            pass

    def stop_consuming(self):
        self._running = False


class MockNeo4jConnector(PersistenceInterface):
    """Simulates a graph database by storing data in memory."""
    
    def __init__(self):
        self._nodes = {}
        
    def connect(self):
        logger.info("[MOCK] Connected to Mock Neo4j (In-Memory).")

    def disconnect(self):
        logger.info("[MOCK] Mock Neo4j disconnected.")

    def save_node(self, node: WorldNode) -> bool:
        self._nodes[node.node_id] = node
        logger.info(f"[MOCK DB] Saved Node: {node.node_id} (Type: {node.node_type})")
        return True

    def load_node(self, node_id: str):
        return self._nodes.get(node_id)

    def delete_node(self, node_id: str) -> bool:
        if node_id in self._nodes:
            del self._nodes[node_id]
            return True
        return False

    def save_graph(self, graph: WorldGraph) -> bool:
        logger.info("[MOCK DB] Graph saved.")
        return True

    def load_graph(self):
        return None
        
    def save_edge(self, edge):
        pass
