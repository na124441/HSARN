# ingestion/world_model_builder/connectors/persistence_interface.py
"""Abstract base class for persistence connectors."""

from abc import ABC, abstractmethod
from typing import Optional
from world_model_builder.models.world_graph import WorldGraph


class PersistenceInterface(ABC):
    """
    Interface for saving and loading the WorldGraph state.
    """

    @abstractmethod
    def connect(self):
        """Establishes a connection to the persistence backend."""
        pass

    @abstractmethod
    def disconnect(self):
        """Closes the connection to the persistence backend."""
        pass

    @abstractmethod
    def save_graph(self, graph: WorldGraph) -> bool:
        """
        Saves the entire WorldGraph state.

        Args:
            graph: The WorldGraph instance to save.

        Returns:
            True if successful, False otherwise.
        """
        pass

    @abstractmethod
    def load_graph(self) -> Optional[WorldGraph]:
        """
        Loads the entire WorldGraph state.

        Returns:
            The loaded WorldGraph instance, or None if not found/error.
        """
        pass

    @abstractmethod
    def save_node(self, node):
        """
        Saves a single WorldNode.

        Args:
            node: The WorldNode instance to save.

        Returns:
            True if successful, False otherwise.
        """
        pass

    @abstractmethod
    def load_node(self, node_id: str):
        """
        Loads a single WorldNode by its ID.

        Args:
            node_id: The unique identifier of the node.

        Returns:
            The loaded WorldNode instance, or None if not found.
        """
        pass

    @abstractmethod
    def delete_node(self, node_id: str) -> bool:
        """
        Deletes a single WorldNode by its ID.

        Args:
            node_id: The unique identifier of the node.

        Returns:
            True if successful, False otherwise.
        """
        pass

    @abstractmethod
    def save_edge(self, edge):
        """
        Saves a single WorldEdge.

        Args:
            edge: The WorldEdge instance to save.

        Returns:
            True if successful, False otherwise.
        """
        pass

    # Add other necessary methods like load_edge, update_node, etc.
    # depending on your persistence strategy and needs.
