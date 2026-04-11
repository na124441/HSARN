# ingestion/world_model_builder/models/node.py
"""Defines the WorldNode model."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Set, Optional, Any
# Assuming geometry is passed as a dict (GeoJSON) initially
# You might use shapely.geometry.base.BaseGeometry in full implementation
from shapely.geometry import shape, Point

from .attribute import Attribute


@dataclass
class WorldNode:
    """
    Represents a node in the digital twin graph.
    E.g., a building, a road segment, an open area.
    """
    node_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    node_type: str = ""  # e.g., "building", "road_segment"
    # Geometry stored as GeoJSON dict for portability
    geometry_geojson: Dict[str, Any] = field(default_factory=dict)
    # Centroid calculated from geometry for fast spatial queries
    centroid_lat: float = 0.0
    centroid_lon: float = 0.0
    # Attributes are stored by name
    attributes: Dict[str, Attribute] = field(default_factory=dict)
    last_update_ts: str = field(default_factory=lambda: datetime.utcnow().isoformat() + 'Z')
    # Event IDs that contributed to this node's state
    source_event_ids: Set[str] = field(default_factory=set)

    def __post_init__(self):
        """Calculate centroid after initialization if geometry is provided."""
        if self.geometry_geojson:
            try:
                geom_shape = shape(self.geometry_geojson)
                centroid_point = geom_shape.centroid
                self.centroid_lat = centroid_point.y
                self.centroid_lon = centroid_point.x
            except Exception as e:
                print(f"Warning: Could not calculate centroid for node {self.node_id}: {e}")
                self.centroid_lat = 0.0
                self.centroid_lon = 0.0

    def get_attribute(self, name: str) -> Optional[Attribute]:
        """Gets an attribute by name."""
        return self.attributes.get(name)

    def set_attribute(self, attr: Attribute):
        """Sets or updates an attribute."""
        self.attributes[attr.name] = attr

    def add_source_event(self, event_id: str):
        """Adds an event ID to the source list."""
        self.source_event_ids.add(event_id)

    def update_timestamp(self):
        """Updates the last update timestamp to now."""
        self.last_update_ts = datetime.utcnow().isoformat() + 'Z'

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the node to a dictionary."""
        return {
            "node_id": self.node_id,
            "node_type": self.node_type,
            "geometry_geojson": self.geometry_geojson,
            "centroid_lat": self.centroid_lat,
            "centroid_lon": self.centroid_lon,
            "attributes": {name: attr.to_dict() for name, attr in self.attributes.items()},
            "last_update_ts": self.last_update_ts,
            "source_event_ids": list(self.source_event_ids)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorldNode':
        """Creates a WorldNode instance from a dictionary."""
        # Handle attributes specially
        attrs_data = data.pop("attributes", {})
        attributes = {name: Attribute.from_dict(attr_data) for name, attr_data in attrs_data.items()}

        # Create the node instance
        node = cls(**data)
        node.attributes = attributes
        return node

    # Optional: Add methods for spatial operations if needed directly on the node
    # def intersects(self, other_geometry: Dict) -> bool: ...
