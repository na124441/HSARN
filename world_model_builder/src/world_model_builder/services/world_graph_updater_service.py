# ingestion/world_model_builder/services/world_graph_updater_service.py
"""
Orchestration service to update the world model graph.
"""
import logging
from world_model_builder.models.node import WorldNode
from world_model_builder.models.attribute import Attribute

logger = logging.getLogger(__name__)

class WorldGraphUpdaterService:
    """Orchestrates the process of updating the graph with new data."""
    
    def __init__(self, persistence):
        self.persistence = persistence
        logger.info("WorldGraphUpdaterService initialized.")

    def process_message(self, message: dict):
        """
        Processes a raw message from the event bus.
        Expected format: {'sensor_id': str, 'sensor_type': str, 'value': float, 'timestamp_utc': str}
        """
        logger.debug(f"Processing message: {message}")
        
        try:
            sensor_id = message.get("sensor_id")
            sensor_type = message.get("sensor_type")
            value = message.get("value")
            timestamp = message.get("timestamp_utc")

            if not sensor_id:
                logger.warning("Message missing sensor_id, skipping.")
                return

            # 1. Create or Update a WorldNode
            # In a real system, we might look up an existing node first.
            # Here, we treat the sensor itself as a node for visualization.
            
            node = WorldNode(
                node_id=sensor_id,
                node_type="sensor",
                # Mock position for visualization based on ID hash or random
                # In prod, this comes from sensor metadata
                centroid_lat=float(hash(sensor_id) % 10), 
                centroid_lon=float(hash(sensor_id + "lon") % 10)
            )
            
            # 2. Add Attributes
            val_attr = Attribute(
                name="reading", 
                distribution_type="Scalar", 
                parameters={"value": value},
                timestamp=timestamp
            )
            type_attr = Attribute(
                name="type",
                distribution_type="Categorical",
                parameters={"value": sensor_type},
                timestamp=timestamp
            )
            
            node.set_attribute(val_attr)
            node.set_attribute(type_attr)
            
            # 3. Persist to Graph Database (Neo4j)
            success = self.persistence.save_node(node)
            
            if success:
                logger.info(f"Successfully updated graph for node: {sensor_id}")
            else:
                logger.error(f"Failed to save node: {sensor_id}")

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
