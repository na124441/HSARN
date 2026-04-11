# ingestion/world_model_builder/models/world_graph.py
"""Defines the WorldGraph model."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List
from .node import WorldNode
from .edge import WorldEdge


@dataclass
class WorldGraph:
    """
    The main container for the digital twin graph.
    Holds collections of nodes and edges.
    """
    nodes: Dict[str, WorldNode] = field(default_factory=dict)  # node_id -> WorldNode
    edges: List[WorldEdge] = field(default_factory=list)  # Simple list for now
    # Consider using a more structured edge storage if needed (e.g., dict keyed by (ingestion, dst))
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')

    def add_node(self, node: WorldNode):
        """Adds a node to the graph."""
        self.nodes[node.node_id] = node
        self._update_timestamp()

    def get_node(self, node_id: str) -> WorldNode:
        """Retrieves a node by its ID."""
        return self.nodes.get(node_id)

    def remove_node(self, node_id: str):
        """Removes a node and associated edges."""
        if node_id in self.nodes:
            del self.nodes[node_id]
            # Remove edges connected to this node
            self.edges = [edge for edge in self.edges if edge.src_node_id != node_id and edge.dst_node_id != node_id]
            self._update_timestamp()

    def add_edge(self, edge: WorldEdge):
        """Adds an edge to the graph."""
        self.edges.append(edge)
        self._update_timestamp()

    def get_edges_for_node(self, node_id: str) -> List[WorldEdge]:
        """Gets all edges connected to a specific node."""
        return [edge for edge in self.edges if edge.src_node_id == node_id or edge.dst_node_id == node_id]

    def _update_timestamp(self):
        """Updates the graph's last updated timestamp."""
        self.last_updated = datetime.utcnow().isoformat() + 'Z'

    def to_dict(self) -> Dict:
        """Serializes the entire graph to a dictionary."""
        return {
            "nodes": {nid: node.to_dict() for nid, node in self.nodes.items()},
            "edges": [edge.to_dict() for edge in self.edges],
            "last_updated": self.last_updated
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'WorldGraph':
        """Creates a WorldGraph instance from a dictionary."""
        nodes_data = data.get("nodes", {})
        edges_data = data.get("edges", [])

        nodes = {nid: WorldNode.from_dict(node_data) for nid, node_data in nodes_data.items()}
        edges = [WorldEdge.from_dict(edge_data) for edge_data in edges_data]

        graph = cls(nodes=nodes, edges=edges)
        # last_updated should ideally come from the data, but we can override it
        graph.last_updated = data.get("last_updated", graph.last_updated)
        return graph

