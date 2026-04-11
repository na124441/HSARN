# ingestion/world_model_builder/services/persistence_service.py
"""
Service responsible for persisting graph data to a database.
"""
import logging

logger = logging.getLogger(__name__)

class PersistenceService:
    """
    Handles the logic for saving, updating, and retrieving nodes and relationships
    from the graph database (e.g., Neo4j).
    """
    def __init__(self, db_connector):
        """Initializes the service with a database connector."""
        self.db = db_connector
        logger.info("PersistenceService initialized.")