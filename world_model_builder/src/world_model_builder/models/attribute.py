# ingestion/world_model_builder/models/attribute.py
"""Defines the Attribute model for storing probabilistic information."""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional


@dataclass
class Attribute:
    """
    Represents a probabilistic attribute of a node or edge.

    Uses a dictionary to store distribution parameters for flexibility.
    Example for Beta distribution: {"distribution": "Beta", "alpha": 5, "beta": 2}
    """
    name: str
    distribution_type: str  # e.g., "Beta", "Normal", "Categorical"
    parameters: Dict[str, Any] = field(default_factory=dict)
    confidence_score: float = 1.0  # Propagated from data quality
    timestamp: Optional[str] = None  # ISO format timestamp of last update

    def get_mean(self) -> float:
        """Calculates the mean of the distribution if possible."""
        if self.distribution_type == "Beta":
            alpha = self.parameters.get("alpha", 1)
            beta = self.parameters.get("beta", 1)
            return alpha / (alpha + beta)
        elif self.distribution_type == "Normal":
            return self.parameters.get("mu", 0.0)
        # Add more cases as needed
        return 0.0  # Default fallback

    def update(self, new_params: Dict[str, Any], confidence: float, timestamp: str):
        """Updates the attribute with new parameters."""
        self.parameters = new_params
        self.confidence_score = confidence
        self.timestamp = timestamp

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the attribute to a dictionary."""
        return {
            "name": self.name,
            "distribution_type": self.distribution_type,
            "parameters": self.parameters,
            "confidence_score": self.confidence_score,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Attribute':
        """Creates an Attribute instance from a dictionary."""
        return cls(**data)

