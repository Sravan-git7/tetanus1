"""
Neo4j Database Module
=====================
Provides a singleton Neo4j driver, connectivity verification, and a Cypher query helper.
No business logic is contained in this module.

Environment Variables (from .env):
    NEO4J_URI      - The bolt/neo4j+s URI for the Neo4j instance
    NEO4J_USERNAME - Username
    NEO4J_PASSWORD - Password
    NEO4J_DATABASE - Database name (e.g. 'neo4j' or a named database)
"""

import os
import logging
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

# -------------------------------------------------------------------
# Configuration – read from environment only, never hardcoded
# -------------------------------------------------------------------
NEO4J_URI = os.getenv("NEO4J_URI", "")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "")
# Use the raw database name from env. On Aura Free, this is the instance identifier.
NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

# Aura Free uses self-signed cert routing: replace neo4j+s:// -> neo4j+ssc://
# This resolves "Unable to retrieve routing information" on some network configs.
_EFFECTIVE_URI = NEO4J_URI.replace("neo4j+s://", "neo4j+ssc://")

# -------------------------------------------------------------------
# Singleton Driver
# -------------------------------------------------------------------
_driver = None  # module-level singleton


def get_driver():
    """
    Returns the module-level Neo4j Driver singleton.
    Initializes it on the first call.
    Returns None if Neo4j configuration is missing or unavailable.
    """
    global _driver
    if _driver is not None:
        return _driver

    if not NEO4J_URI or not NEO4J_USERNAME or not NEO4J_PASSWORD:
        logger.warning("Neo4j credentials not configured. NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD must be set.")
        return None

    try:
        from neo4j import GraphDatabase
        _driver = GraphDatabase.driver(
            _EFFECTIVE_URI,
            auth=(NEO4J_USERNAME, NEO4J_PASSWORD),
        )
        logger.info(f"Neo4j driver initialized (URI: {_EFFECTIVE_URI}).")
        return _driver
    except Exception as e:
        logger.error(f"Failed to initialize Neo4j driver: {e}")
        _driver = None
        return None


def verify_connectivity() -> bool:
    """
    Verifies that the Neo4j connection is alive.
    Returns True on success, False on failure.
    """
    driver = get_driver()
    if driver is None:
        return False
    try:
        driver.verify_connectivity()
        return True
    except Exception as e:
        logger.error(f"Neo4j connectivity check failed: {e}")
        return False


def close_driver() -> None:
    """Gracefully closes the Neo4j driver singleton."""
    global _driver
    if _driver is not None:
        try:
            _driver.close()
            logger.info("Neo4j driver closed.")
        except Exception as e:
            logger.warning(f"Error while closing Neo4j driver: {e}")
        finally:
            _driver = None


def run_query(cypher: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    Executes a read-only Cypher query and returns results as a list of plain dicts.

    Args:
        cypher:     The Cypher query string.
        parameters: Optional dict of query parameters.

    Returns:
        A list of records as plain Python dicts, or an empty list on error.
    """
    driver = get_driver()
    if driver is None:
        logger.warning("Neo4j driver not available – returning empty result set.")
        return []

    parameters = parameters or {}
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            result = session.run(cypher, parameters)
            return [record.data() for record in result]
    except Exception as e:
        logger.error(f"Cypher query failed: {e}\nQuery: {cypher}\nParams: {parameters}")
        return []


# -------------------------------------------------------------------
# Quick self-test when run directly
# -------------------------------------------------------------------
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ok = verify_connectivity()
    if ok:
        print("✓ Neo4j connection verified.")
        rows = run_query("MATCH (n) RETURN labels(n) AS labels, COUNT(n) AS count")
        for row in rows:
            print(row)
    else:
        print("✗ Neo4j connection failed.")
