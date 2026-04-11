# ingestion/world_model_builder/models/edge.py
"""Defines the WorldEdge model."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional

# Similar to Node, geometry can be stored as GeoJSON dict
# from shapely.geometry import shape, LineString # For more advanced ops

@dataclass
class WorldEdge:
    """
    Represents a connection between two WorldNodes in the digital twin graph.
    E.g., a path between a road segment and a building.
    """
    edge_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    src_node_id: str = ""
    dst_node_id: str = ""
    # Optional geometry (e.g., LineString)
    geometry_geojson: Optional[Dict[str, Any]] = None
    length_meters: float = 0.0 # Calculated or provided
    base_traversal_cost: float = 0.0 # Nominal cost (e.g., travel time)
    dynamic_risk_factor: float = 0.0 # [0, 1] risk score, updated dynamically
    last_update_ts: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')

    def update_risk(self, new_risk: float):
        """Updates the dynamic risk factor."""
        self.dynamic_risk_factor = max(0.0, min(1.0, new_risk)) # Clamp to [0,1]
        self.update_timestamp()

    def update_timestamp(self):
        """Updates the last update timestamp to now."""
        self.last_update_ts = datetime.utcnow().isoformat() + 'Z'

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the edge to a dictionary."""
        return {
            "edge_id": self.edge_id,
            "src_node_id": self.src_node_id,
            "dst_node_id": self.dst_node_id,
            "geometry_geojson": self.geometry_geojson,
            "length_meters": self.length_meters,
            "base_traversal_cost": self.base_traversal_cost,
            "dynamic_risk_factor": self.dynamic_risk_factor,
            "last_update_ts": self.last_update_ts,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorldEdge':
        """Creates a WorldEdge instance from a dictionary."""
        return cls(**data)

