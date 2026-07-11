import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

from app.utils.helpers import save_json
from app.utils.constants import GRAPH_FILE

from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.mission_repository import MissionRepository
from app.repositories.similar_product_repository import SimilarProductRepository

logger = logging.getLogger(__name__)


def _neo4j_available() -> bool:
    """Returns True when a live Neo4j instance is reachable."""
    try:
        from app.database.neo4j import verify_connectivity
        return verify_connectivity()
    except Exception:
        return False


class GraphBuilder:
    """
    Service to construct a Knowledge Graph from live database records.
    Generates a graph.json containing nodes and edges.
    """

    def __init__(self):
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Dict[str, str]] = []
        
        self.products: List[Dict[str, Any]] = []
        self.categories: List[Dict[str, Any]] = []
        self.missions: List[Dict[str, Any]] = []
        self.similar_products_list: List[Dict[str, Any]] = []
        
        self.product_repo = ProductRepository()
        self.category_repo = CategoryRepository()
        self.mission_repo = MissionRepository()
        self.similar_product_repo = SimilarProductRepository()

    def load_data(self) -> None:
        """
        Loads data exclusively from Supabase repositories into memory.
        """
        # 1. Fetch Categories
        self.categories = self.category_repo.get_all_categories()
        
        # 2. Fetch Products
        # Since we don't have a get_all_products() interface, we fetch by all category IDs
        cat_ids = [str(c["id"]) for c in self.categories if c.get("id")]
        if cat_ids:
            self.products = self.product_repo.get_products_by_category_ids(cat_ids)
            
        # 3. Fetch Similar Products
        for product in self.products:
            pid = str(product.get("id"))
            if pid:
                similars = self.similar_product_repo.get_similar_products(pid)
                if similars:
                    self.similar_products_list.extend(similars)
                    
        # 4. Missions
        # Missions are dynamic and user-specific. We leave them empty to force RecommendationEngine
        # to use its runtime fallback to category traversal, which is the correct behavior for live APIs.
        self.missions = []

    def _add_node(self, node_id: str, node_type: str, label: str, properties: Dict[str, Any]) -> None:
        """Helper to add a node while avoiding duplicates."""
        import uuid
        from datetime import datetime, date
        from decimal import Decimal
        
        def _serialize(obj):
            if isinstance(obj, (uuid.UUID, datetime, date)):
                return str(obj)
            if isinstance(obj, Decimal):
                return float(obj)
            if isinstance(obj, dict):
                return {k: _serialize(v) for k, v in obj.items()}
            if isinstance(obj, list):
                return [_serialize(i) for i in obj]
            return obj

        # Convert IDs to strings for robust graph indexing
        node_id = str(node_id)
        if node_id not in self.nodes:
            self.nodes[node_id] = {
                "id": node_id,
                "type": node_type,
                "label": str(label),
                "properties": _serialize(properties)
            }

    def _add_edge(self, source: str, target: str, relationship: str) -> None:
        """Helper to add an edge."""
        self.edges.append({
            "source": str(source),
            "target": str(target),
            "relationship": relationship
        })

    def build_nodes(self) -> None:
        """
        Builds Category, Product, and Brand nodes.
        """
        # 1. Category Nodes
        for category in self.categories:
            cat_id = category.get("id")
            if cat_id:
                self._add_node(
                    node_id=cat_id,
                    node_type="Category",
                    label=category.get("name", "Unknown Category"),
                    properties=category
                )

        # 2. Product & Brand Nodes
        for product in self.products:
            prod_id = product.get("id")
            brand = product.get("brand")
            
            if prod_id:
                self._add_node(
                    node_id=prod_id,
                    node_type="Product",
                    label=product.get("name", "Unknown Product"),
                    properties=product
                )
                
            if brand:
                brand_id = f"brand_{brand.lower().replace(' ', '_')}"
                self._add_node(
                    node_id=brand_id,
                    node_type="Brand",
                    label=brand,
                    properties={"name": brand}
                )

    def build_edges(self) -> None:
        """
        Builds relationships between the nodes.
        """
        # 1. Category -> HAS_PRODUCT & Brand -> SELLS -> Product
        for product in self.products:
            prod_id = product.get("id")
            cat_id = product.get("category_id")
            brand = product.get("brand")
            
            if not prod_id:
                continue
                
            if cat_id:
                self._add_edge(cat_id, prod_id, "HAS_PRODUCT")
                
            if brand:
                brand_id = f"brand_{brand.lower().replace(' ', '_')}"
                self._add_edge(brand_id, prod_id, "MAKES")

        # 2. Product -> SIMILAR_TO -> Product
        for relation in self.similar_products_list:
            source_id = relation.get("product_id")
            target_id = relation.get("similar_product_id")
            if source_id and target_id:
                self._add_edge(source_id, target_id, "SIMILAR_TO")

    def export_graph(self) -> None:
        """
        Exports the constructed graph.
        - If Neo4j is available: writes nodes and edges to Neo4j (MERGE semantics).
        - Otherwise: writes to graph.json (original behaviour).
        """
        if _neo4j_available():
            self._export_to_neo4j()
        else:
            graph_data = {
                "nodes": list(self.nodes.values()),
                "edges": self.edges
            }
            save_json(GRAPH_FILE, graph_data)
            logger.info(f"Graph exported to graph.json ({len(self.nodes)} nodes, {len(self.edges)} edges).")

    def _export_to_neo4j(self) -> None:
        """
        Writes nodes and edges to Neo4j using MERGE to avoid duplicates.
        Skips categories/products that Neo4j already knows about.
        This is an additive sync – existing Neo4j data is not deleted.
        """
        from app.database.neo4j import run_query
        logger.info("GraphBuilder: exporting graph to Neo4j...")

        # Upsert nodes
        for node in self.nodes.values():
            ntype = node.get("type", "Node")
            props = {"id": node.get("id"), "name": node.get("label")}
            props.update(node.get("properties", {}))
            # Keep only primitive-safe values for Cypher
            safe_props = {k: (str(v) if not isinstance(v, (str, int, float, bool, type(None))) else v)
                         for k, v in props.items()}
            cypher = f"MERGE (n:{ntype} {{id: $id}}) SET n += $props"
            run_query(cypher, {"id": safe_props.get("id"), "props": safe_props})

        # Upsert edges
        for edge in self.edges:
            rel = edge.get("relationship", "RELATED")
            cypher = f"""
                MATCH (a {{id: $source}}), (b {{id: $target}})
                MERGE (a)-[:{rel}]->(b)
            """
            run_query(cypher, {"source": str(edge["source"]), "target": str(edge["target"])})

        logger.info(f"GraphBuilder: Neo4j export complete ({len(self.nodes)} nodes, {len(self.edges)} edges).")

    def build_graph(self) -> None:
        """
        Orchestrates the loading, building, and exporting of the Knowledge Graph.
        """
        self.load_data()
        self.build_nodes()
        self.build_edges()
        if _neo4j_available():
            logger.info("GraphBuilder: Neo4j detected – will sync graph to Neo4j.")
        else:
            logger.info("GraphBuilder: Neo4j not available – will export to graph.json.")
        self.export_graph()

if __name__ == "__main__":
    import sys
    import os
    # Ensure the root directory is in sys.path when running this script directly
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
    builder = GraphBuilder()
    builder.build_graph()
    print("Graph built successfully.")
