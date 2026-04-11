# ingestion/world_model_builder/connectors/neo4j_connector.py
"""Neo4j implementation of the PersistenceInterface."""

import logging
from typing import Optional
from neo4j import GraphDatabase, Driver
from neo4j.exceptions import ServiceUnavailable, AuthError

logger = logging.getLogger(__name__)


class Neo4jConnector:
    """
    Connector for interacting with a Neo4j graph database.
    """
    def __init__(self, uri: str, user: str, password: str):
        """
        Initializes the Neo4j connector.

        Args:
            uri: The URI of the Neo4j instance (e.g., 'bolt://localhost:7687').
            user: The username for authentication.
            password: The password for authentication.
        """
        self.uri = uri
        self.user = user
        self.password = password
        self.driver: Optional[Driver] = None

    def connect(self):
        """Establishes a connection to the Neo4j database."""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # Test the connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info("Connected to Neo4j")
        except (ServiceUnavailable, AuthError) as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    def close(self):
        """Closes the connection to the Neo4j database."""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j connection closed")
