# ingestion/world_model_builder/services/persistence_service.py
"""Service for interacting with the WorldGraph persistence layer."""

import logging
from typing import Optional

from ..models.world_graph import WorldGraph
from ..models.node import WorldNode
from ..connectors.persistence_interface import PersistenceInterface

logger = logging.getLogger(__name__)

class PersistenceService:
    """
    Service to handle loading and saving the WorldGraph and its components.
    Delegates actual I/O to a PersistenceInterface connector.
    """

    def __init__(self, connector: PersistenceInterface):
        """
        Initializes the PersistenceService.

        Args:
            connector: An instance of a class implementing PersistenceInterface.
        """
        self.connector = connector
        self.graph_cache: Optional[WorldGraph] = None # Simple in-memory cache

    def connect(self):
        """Connects the underlying persistence system."""
        self.connector.connect()

    def disconnect(self):
        """Disconnects the underlying persistence system."""
        self.connector.disconnect()

    def load_or_initialize_graph(self) -> WorldGraph:
        """
        Loads the graph from persistence, or initializes a new one if none exists.
        Uses a simple in-memory cache.
        """
        if self.graph_cache is not None:
            logger.debug("Returning cached WorldGraph")
            return self.graph_cache

        logger.info("Loading WorldGraph from persistence...")
        loaded_graph = self.connector.load_graph()
        if loaded_graph:
            self.graph_cache = loaded_graph
            logger.info("WorldGraph loaded successfully.")
        else:
            logger.info("No existing WorldGraph found. Initializing a new one.")
            self.graph_cache = WorldGraph()
        return self.graph_cache

    def save_graph(self, graph: WorldGraph) -> bool:
        """
        Saves the graph to persistence and updates the cache.

        Args:
            graph: The WorldGraph instance to save.

        Returns:
            True if successful, False otherwise.
        """
        logger.info("Saving WorldGraph to persistence...")
        success = self.connector.save_graph(graph)
        if success:
            self.graph_cache = graph # Update cache on successful save
            logger.info("WorldGraph saved successfully.")
        else:
            logger.error("Failed to save WorldGraph.")
        return success

    def save_node(self, node: WorldNode) -> bool:
        """
        Saves a single node and updates it in the cached graph.

        Args:
            node: The WorldNode to save.

        Returns:
            True if successful, False otherwise.
        """
        logger.debug(f"Saving node {node.node_id}...")
        success = self.connector.save_node(node)
        if success and self.graph_cache:
            self.graph_cache.nodes[node.node_id] = node # Update cache
            logger.debug(f"Node {node.node_id} saved and cache updated.")
        elif not success:
             logger.error(f"Failed to save node {node.node_id}.")
        return success

    # Add other methods like load_node, delete_node if needed frequently
    # Or delegate directly to the connector if less common.

