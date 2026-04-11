# ingestion/world_model_builder/utils/geometry_utils.py
"""Geometric utility functions."""

import logging
from typing import Tuple, Union
from shapely.geometry import Polygon, shape
from shapely.geometry.base import BaseGeometry

logger = logging.getLogger(__name__)

def calculate_iou(poly1: Union[Polygon, dict], poly2: Union[Polygon, dict]) -> float:
    """
    Calculates Intersection over Union (IoU) for two polygons.

    Args:
        poly1: A Shapely Polygon or a GeoJSON-like dict.
        poly2: A Shapely Polygon or a GeoJSON-like dict.

    Returns:
        The IoU value between 0 and 1.
    """
    try:
        if isinstance(poly1, dict):
            poly1 = shape(poly1)
        if isinstance(poly2, dict):
            poly2 = shape(poly2)

        if not isinstance(poly1, Polygon) or not isinstance(poly2, Polygon):
            logger.warning("calculate_iou: Inputs must be Polygons.")
            return 0.0

        intersection_area = poly1.intersection(poly2).area
        union_area = poly1.union(poly2).area
        if union_area == 0:
            return 0.0
        return intersection_area / union_area
    except Exception as e:
        logger.warning(f"Error calculating IoU: {e}")
        return 0.0

def get_centroid(geometry: Union[BaseGeometry, dict]) -> Tuple[float, float]:
    """
    Gets the centroid (x, y) of a geometry.

    Args:
        geometry: A Shapely geometry object or a GeoJSON-like dict.

    Returns:
        A tuple (longitude, latitude) representing the centroid.
    """
    try:
        if isinstance(geometry, dict):
            geom_obj = shape(geometry)
        else:
            geom_obj = geometry

        centroid_point = geom_obj.centroid
        return (centroid_point.x, centroid_point.y)
    except Exception as e:
        logger.error(f"Error getting centroid: {e}")
        return (0.0, 0.0) # Default fallback

# Add more functions like simplify_geometry, buffer_point, etc. as needed.

