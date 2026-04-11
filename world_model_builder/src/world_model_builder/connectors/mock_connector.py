# ingestion/world_model_builder/connectors/mock_connector.py
"""
A mock persistence connector for local development without a real database.
"""
import logging
from .persistence_interface import PersistenceInterface
from ..models.world_graph import WorldGraph

logger = logging.getLogger(__name__)

class MockPersistenceConnector(PersistenceInterface):
    """A mock persistence connector that logs actions instead of saving to a DB."""
    def connect(self):
        logger.info("[MOCK] MockPersistenceConnector: connect() called.")

    def disconnect(self):
        logger.info("[MOCK] MockPersistenceConnector: disconnect() called.")

    def save_graph(self, graph: WorldGraph) -> bool:
        logger.info(f"[MOCK] save_graph called for graph with {len(graph.nodes)} nodes.")
        return True

    def load_graph(self) -> WorldGraph:
        logger.info("[MOCK] load_graph called. Returning a new, empty graph.")
        return WorldGraph()

    def save_node(self, node) -> bool:
        logger.info(f"[MOCK] save_node called for node_id: {node.node_id}")
        return True

    def load_node(self, node_id: str):
        logger.info(f"[MOCK] load_node called for node_id: {node_id}. Returning None.")
        return None

    def delete_node(self, node_id: str) -> bool:
        logger.info(f"[MOCK] delete_node called for node_id: {node_id}")
        return True

    def save_edge(self, edge) -> bool:
        logger.info(f"[MOCK] save_edge called for edge_id: {edge.edge_id}")
        return True