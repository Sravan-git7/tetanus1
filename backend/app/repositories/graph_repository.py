"""
Graph Repository (Neo4j)
========================
Executes Cypher queries against Neo4j and returns plain Python dicts.
Contains NO recommendation logic, NO ranking, NO scoring.

All node properties stored in Neo4j are returned as-is.
PostgreSQL (via ProductRepository) remains the authoritative source
of full product metadata.
"""

import logging
from typing import Any, Dict, List, Optional

from app.database.neo4j import run_query

logger = logging.getLogger(__name__)


class GraphRepository:
    """
    Data-access layer for Neo4j graph queries.
    Every method returns plain Python dicts or lists of dicts.
    """

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------
    def get_categories(self) -> List[Dict[str, Any]]:
        """Return all Category nodes."""
        cypher = """
            MATCH (c:Category)
            RETURN c.id AS id, c.name AS name
            ORDER BY c.name
        """
        return run_query(cypher)

    # ------------------------------------------------------------------
    # Products for a category
    # ------------------------------------------------------------------
    def get_products_for_category(self, category_name: str) -> List[Dict[str, Any]]:
        """
        Return Product nodes linked to a Category node by name.
        Relationship: (Category)-[:HAS_PRODUCT]->(Product)
        """
        cypher = """
            MATCH (c:Category)-[:HAS_PRODUCT]->(p:Product)
            WHERE toLower(c.name) = toLower($category_name)
            RETURN p.id AS id, p.name AS name, p.category_id AS category_id
        """
        return run_query(cypher, {"category_name": category_name})

    def get_products_for_category_id(self, category_id: str) -> List[Dict[str, Any]]:
        """
        Return Product nodes linked to a Category node by ID.
        """
        cypher = """
            MATCH (c:Category)-[:HAS_PRODUCT]->(p:Product)
            WHERE c.id = $category_id
            RETURN p.id AS id, p.name AS name, p.category_id AS category_id
        """
        return run_query(cypher, {"category_id": category_id})

    # ------------------------------------------------------------------
    # Similar products
    # ------------------------------------------------------------------
    def get_similar_products(self, product_id: str) -> List[Dict[str, Any]]:
        """
        Return Product nodes similar to the given product.
        Relationship: (Product)-[:SIMILAR_TO]->(Product)
        """
        cypher = """
            MATCH (p:Product)-[:SIMILAR_TO]->(s:Product)
            WHERE p.id = $product_id
            RETURN s.id AS id, s.name AS name, s.category_id AS category_id
        """
        return run_query(cypher, {"product_id": product_id})

    # ------------------------------------------------------------------
    # Brand
    # ------------------------------------------------------------------
    def get_brand(self, product_id: str) -> Optional[Dict[str, Any]]:
        """
        Return the Brand node for a given product.
        Relationship: (Brand)-[:SELLS]->(Product)
        """
        cypher = """
            MATCH (b:Brand)-[:SELLS]->(p:Product)
            WHERE p.id = $product_id
            RETURN b.id AS id, b.name AS name
            LIMIT 1
        """
        rows = run_query(cypher, {"product_id": product_id})
        return rows[0] if rows else None

    # ------------------------------------------------------------------
    # Neighbours
    # ------------------------------------------------------------------
    def get_neighbors(self, node_id: str, relationship: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Return direct neighbours of any node in the graph.
        Optionally filter by relationship type.
        """
        if relationship:
            cypher = f"""
                MATCH (n {{id: $node_id}})-[r:{relationship}]->(m)
                RETURN m.id AS id, m.name AS name, labels(m) AS labels, type(r) AS relationship
            """
        else:
            cypher = """
                MATCH (n {id: $node_id})-[r]->(m)
                RETURN m.id AS id, m.name AS name, labels(m) AS labels, type(r) AS relationship
            """
        return run_query(cypher, {"node_id": node_id})

    # ------------------------------------------------------------------
    # Single product
    # ------------------------------------------------------------------
    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Return a single Product node by ID."""
        cypher = """
            MATCH (p:Product {id: $product_id})
            RETURN p.id AS id, p.name AS name, p.category_id AS category_id
            LIMIT 1
        """
        rows = run_query(cypher, {"product_id": product_id})
        return rows[0] if rows else None

    # ------------------------------------------------------------------
    # Graph statistics (for diagnostics / validation)
    # ------------------------------------------------------------------
    def count_nodes(self) -> int:
        """Return total number of nodes in the graph."""
        rows = run_query("MATCH (n) RETURN COUNT(n) AS count")
        return rows[0]["count"] if rows else 0

    def count_relationships(self) -> int:
        """Return total number of relationships in the graph."""
        rows = run_query("MATCH ()-[r]->() RETURN COUNT(r) AS count")
        return rows[0]["count"] if rows else 0

    def get_labels(self) -> List[str]:
        """Return all node labels present in the graph."""
        rows = run_query("CALL db.labels() YIELD label RETURN label")
        return [r["label"] for r in rows]

    def get_relationship_types(self) -> List[str]:
        """Return all relationship types present in the graph."""
        rows = run_query("CALL db.relationshipTypes() YIELD relationshipType RETURN relationshipType")
        return [r["relationshipType"] for r in rows]

    def get_products_for_categories(self, category_names: List[str]) -> List[Dict[str, Any]]:
        """
        Bulk fetch: return all Product nodes linked to any of the given category names.
        Deduplication is done in Cypher via DISTINCT.
        """
        if not category_names:
            return []
        cypher = """
            MATCH (c:Category)-[:HAS_PRODUCT]->(p:Product)
            WHERE toLower(c.name) IN $cat_names
            RETURN DISTINCT p.id AS id, p.name AS name, p.category_id AS category_id
        """
        lower_names = [n.lower() for n in category_names]
        return run_query(cypher, {"cat_names": lower_names})
