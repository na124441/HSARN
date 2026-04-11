"""
Custom exceptions for the World Model Builder application.
"""

class WorldModelError(Exception):
    """Base exception for all World Model Builder errors."""
    pass


class ConfigurationError(WorldModelError):
    """Raised when there is an issue with the configuration."""
    pass


class ConnectionError(WorldModelError):
    """Raised when a connection to an external service (Neo4j, Redis, Kafka) fails."""
    pass


class DataValidationError(WorldModelError):
    """Raised when incoming data fails validation checks."""
    pass


class PersistenceError(WorldModelError):
    """Raised when a persistence operation fails."""
    pass


class MatchingError(WorldModelError):
    """Raised when node matching fails."""
    pass
