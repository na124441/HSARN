# ingestion/world_model_builder/utils/serialization_utils.py
"""Serialization utility functions for models."""

import json
import logging
from datetime import datetime, date
from typing import Any

from world_model_builder.models.world_graph import WorldGraph
from world_model_builder.models.node import WorldNode
from world_model_builder.models.edge import WorldEdge
from world_model_builder.models.attribute import Attribute

logger = logging.getLogger(__name__)

class ModelJSONEncoder(json.JSONEncoder):
    """
    Custom JSON encoder to handle model objects and special types like datetime.
    """
    def default(self, obj):
        if isinstance(obj, (WorldGraph, WorldNode, WorldEdge, Attribute)):
            return obj.to_dict()
        elif isinstance(obj, (datetime, date)):
            return obj.isoformat()
        elif isinstance(obj, set):
             return list(obj) # Convert sets to lists for JSON
        # Add other custom types if needed
        return super().default(obj)

def serialize_model(model_instance: Any) -> str:
    """
    Serializes a model instance (or graph) to a JSON string.

    Args:
        model_instance: An instance of WorldGraph, WorldNode, etc.

    Returns:
        A JSON string representation.
    """
    try:
        return json.dumps(model_instance, cls=ModelJSONEncoder, indent=2)
    except Exception as e:
        logger.error(f"Error serializing model: {e}")
        return "{}" # Return empty JSON on error

def deserialize_world_graph(json_str: str) -> WorldGraph:
    """
    Deserializes a JSON string back into a WorldGraph instance.

    Args:
        json_str: The JSON string representation.

    Returns:
        A WorldGraph instance.
    """
    try:
        data = json.loads(json_str)
        return WorldGraph.from_dict(data)
    except Exception as e:
        logger.error(f"Error deserializing WorldGraph: {e}")
        # Depending on error handling policy, you might return None or raise
        raise # Re-raise for caller to handle

# Add specific deserializers for Node, Edge if needed separately,
# though `from_dict` methods on the classes themselves are often sufficient.
