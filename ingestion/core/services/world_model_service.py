import json
import logging
import random
from pathlib import Path
from typing import List, Dict, Any

from ingestion.api.schemas.world_model_schemas import Node, Edge, WorldGraph
from ingestion.api.schemas.sensor_schemas import SensorData # To read sensor data

logger = logging.getLogger(__name__)

class WorldModelService:
    def __init__(self, sensor_data_path: Path = Path("data/sensor_data.json")):
        self.sensor_data_path = sensor_data_path

    def _load_sensor_data(self) -> List[SensorData]:
        """
        Loads sensor data from the specified JSON file.
        """
        if not self.sensor_data_path.exists():
            logger.warning(f"Sensor data file not found at {self.sensor_data_path}. Returning empty list.")
            return []
        
        try:
            with self.sensor_data_path.open('r') as f:
                raw_data = json.load(f)
            return [SensorData(**record) for record in raw_data]
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding JSON from {self.sensor_data_path}: {e}")
            return []
        except Exception as e:
            logger.error(f"An unexpected error occurred while loading sensor data: {e}")
            return []

    def build_world_model(self) -> WorldGraph:
        """
        Processes sensor data into a graph structure representing the world model.
        """
        sensor_records = self._load_sensor_data()
        logger.info(f"Loaded {len(sensor_records)} sensor records for world model building.")

        nodes: List[Node] = []
        edges: List[Edge] = []
        node_registry: Dict[str, Node] = {}

        for record in sensor_records:
            sensor_id = record.sensor_id
            if sensor_id in node_registry:
                continue # Skip if node already processed

            node_type = 'sensor'
            if 'building' in sensor_id.lower():
                node_type = 'building'
            elif 'road' in sensor_id.lower():
                node_type = 'road'
            elif record.sensor_type in ['Seismic Magnitude', 'Thermal Camera']: # Use actual sensor_type from schema
                node_type = 'hazard'

            # Generate random coordinates for visualization purposes
            # In a real system, these would come from actual sensor location data
            x_coord = random.uniform(50, 950)
            y_coord = random.uniform(50, 750)

            node = Node(
                id=sensor_id,
                type=node_type,
                x=x_coord,
                y=y_coord,
                attributes={
                    'sensor_type': record.sensor_type,
                    'value': record.value,
                    'timestamp': record.timestamp
                }
            )
            nodes.append(node)
            node_registry[sensor_id] = node

        # Create some arbitrary edges for visualization
        node_list = list(node_registry.values())
        for i in range(len(node_list)):
            for j in range(i + 1, len(node_list)):
                node1 = node_list[i]
                node2 = node_list[j]
                # Connect nodes if they are "close" in the generated 2D space
                dist = ((node1.x - node2.x)**2 + (node1.y - node2.y)**2)**0.5
                if dist < 350: # Arbitrary distance threshold
                    edges.append(Edge(src=EdgeSourceDestination(id=node1.id), dst=EdgeSourceDestination(id=node2.id)))

        logger.info(f"Built world model with {len(nodes)} nodes and {len(edges)} edges.")
        return WorldGraph(Nodes=nodes, Edges=edges)
