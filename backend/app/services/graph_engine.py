"""
Graph Engine
============
Read-only query layer for the Knowledge Graph.

Public interface is UNCHANGED from the previous version that used graph.json.
Internally, the engine now prefers Neo4j (via GraphRepository) when available
and silently falls back to the graph.json file cache when Neo4j is unavailable.

Nothing outside this module needs to change.
"""

import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

from app.utils.helpers import load_json
from app.utils.constants import GRAPH_FILE
from app.database.neo4j import verify_connectivity

logger = logging.getLogger(__name__)


class GraphEngine:
    """
    Read-only Graph Engine for querying the Knowledge Graph.

    Strategy:
        1. Try to connect to Neo4j on startup.
        2. If Neo4j is available, delegate all queries to GraphRepository.
        3. If Neo4j is unavailable, load graph.json and use in-memory indexes
           (identical behaviour to the original implementation).
    """

    def __init__(self, graph_path: Path = GRAPH_FILE):
        self.graph_path = graph_path
        self._use_neo4j: bool = False
        self._graph_repo = None

        # Try Neo4j first
        try:
            neo4j_ok = verify_connectivity()
            if neo4j_ok:
                from app.repositories.graph_repository import GraphRepository
                self._graph_repo = GraphRepository()
                self._use_neo4j = True
                logger.info("GraphEngine: using Neo4j backend.")
            else:
                logger.warning("GraphEngine: Neo4j not available, falling back to graph.json.")
        except Exception as e:
            logger.warning(f"GraphEngine: Neo4j init error ({e}), falling back to graph.json.")

        # In-memory indexes (used only when Neo4j is unavailable)
        self.graph_data: Dict[str, Any] = {"nodes": [], "edges": []}
        self.nodes_by_id: Dict[str, Dict[str, Any]] = {}
        self.nodes_by_type: Dict[str, List[Dict[str, Any]]] = {}
        self.nodes_by_name: Dict[str, Dict[str, Any]] = {}
        self.out_edges: Dict[str, Dict[str, List[str]]] = {}
        self.in_edges: Dict[str, Dict[str, List[str]]] = {}

        if not self._use_neo4j:
            self._load_and_index_graph()

    # ------------------------------------------------------------------
    # Internal – graph.json loader (fallback only)
    # ------------------------------------------------------------------
    def _load_and_index_graph(self) -> None:
        """Loads graph.json and builds internal indexes for O(1) lookups."""
        self.graph_data = load_json(
            self.graph_path,
            default_factory=lambda: {"nodes": [], "edges": []}
        )

        for node in self.graph_data.get("nodes", []):
            node_id = node.get("id")
            node_type = node.get("type")
            node_label = node.get("label")

            if node_id:
                self.nodes_by_id[node_id] = node
            if node_type:
                self.nodes_by_type.setdefault(node_type, []).append(node)
            if node_label:
                self.nodes_by_name[node_label] = node

        for edge in self.graph_data.get("edges", []):
            source = edge.get("source")
            target = edge.get("target")
            relationship = edge.get("relationship")

            if source and target and relationship:
                self.out_edges.setdefault(source, {}).setdefault(relationship, []).append(target)
                self.in_edges.setdefault(target, {}).setdefault(relationship, []).append(source)

    # ------------------------------------------------------------------
    # Public Interface (UNCHANGED)
    # ------------------------------------------------------------------

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Returns a node by its ID."""
        if self._use_neo4j:
            return self._graph_repo.get_product_by_id(node_id)
        return self.nodes_by_id.get(node_id)

    def get_nodes_by_type(self, node_type: str) -> List[Dict[str, Any]]:
        """Returns all nodes of a specific type (e.g., Mission, Category, Product, Brand)."""
        if self._use_neo4j:
            if node_type == "Category":
                rows = self._graph_repo.get_categories()
                # Normalize to the graph.json node shape
                return [{"id": r["id"], "type": "Category", "label": r["name"], "properties": r} for r in rows]
            # For other types, fall through to empty (Neo4j doesn't store Mission nodes)
            return []
        return self.nodes_by_type.get(node_type, [])

    def get_categories_for_mission(self, mission_name: str) -> List[str]:
        """
        Returns a list of Category names for a given Mission name.
        Path: Mission -> REQUIRES -> Category.
        Note: in the Neo4j backend, mission-category mapping is handled by
              MissionEngine / IntentService (runtime). This method returns []
              when using Neo4j to avoid stale pre-loaded mission nodes.
        """
        if self._use_neo4j:
            # Missions are dynamic; IntentService owns this mapping at runtime.
            return []
        mission_node = self.nodes_by_name.get(mission_name)
        if not mission_node or mission_node.get("type") != "Mission":
            return []
        mission_id = mission_node["id"]
        category_ids = self.out_edges.get(mission_id, {}).get("REQUIRES", [])
        return [
            self.nodes_by_id[cat_id].get("label", "Unknown")
            for cat_id in category_ids
            if cat_id in self.nodes_by_id
        ]

    def get_products_for_category(self, category_name: str) -> List[Dict[str, Any]]:
        """
        Returns a list of Product nodes for a given Category name.
        Path: Category -> HAS_PRODUCT -> Product.
        """
        if self._use_neo4j:
            rows = self._graph_repo.get_products_for_category(category_name)
            # Normalize to graph.json node shape
            return [
                {"id": r["id"], "type": "Product", "label": r.get("name", ""), "properties": r}
                for r in rows
            ]
        cat_node = self.nodes_by_name.get(category_name)
        if not cat_node or cat_node.get("type") != "Category":
            return []
        cat_id = cat_node["id"]
        product_ids = self.out_edges.get(cat_id, {}).get("HAS_PRODUCT", [])
        return [self.nodes_by_id[pid] for pid in product_ids if pid in self.nodes_by_id]

    def get_similar_products(self, product_name: str) -> List[Dict[str, Any]]:
        """
        Returns a list of Product nodes similar to the given Product name.
        Path: Product -> SIMILAR_TO -> Product.
        """
        if self._use_neo4j:
            # Resolve name -> id first
            cypher = "MATCH (p:Product) WHERE toLower(p.name) = toLower($name) RETURN p.id AS id LIMIT 1"
            from app.database.neo4j import run_query
            rows = run_query(cypher, {"name": product_name})
            if not rows:
                return []
            product_id = rows[0]["id"]
            similar = self._graph_repo.get_similar_products(product_id)
            return [
                {"id": r["id"], "type": "Product", "label": r.get("name", ""), "properties": r}
                for r in similar
            ]
        prod_node = self.nodes_by_name.get(product_name)
        if not prod_node or prod_node.get("type") != "Product":
            return []
        prod_id = prod_node["id"]
        similar_ids = self.out_edges.get(prod_id, {}).get("SIMILAR_TO", [])
        return [self.nodes_by_id[pid] for pid in similar_ids if pid in self.nodes_by_id]

    def get_brand_for_product(self, product_name: str) -> Optional[Dict[str, Any]]:
        """
        Returns the Brand node for a given Product name.
        Path: Brand -> SELLS -> Product.
        """
        if self._use_neo4j:
            cypher = "MATCH (p:Product) WHERE toLower(p.name) = toLower($name) RETURN p.id AS id LIMIT 1"
            from app.database.neo4j import run_query
            rows = run_query(cypher, {"name": product_name})
            if not rows:
                return None
            brand = self._graph_repo.get_brand(rows[0]["id"])
            if brand:
                return {"id": brand["id"], "type": "Brand", "label": brand.get("name", ""), "properties": brand}
            return None
        prod_node = self.nodes_by_name.get(product_name)
        if not prod_node or prod_node.get("type") != "Product":
            return None
        prod_id = prod_node["id"]
        brand_ids = self.in_edges.get(prod_id, {}).get("SELLS", [])
        if brand_ids:
            return self.nodes_by_id.get(brand_ids[0])
        return None

    def get_related_products_for_mission(self, mission_name: str) -> List[Dict[str, Any]]:
        """
        Returns a unique list of Product nodes related to a Mission.
        Path: Mission -> Categories -> Products.
        No ranking or filtering.
        """
        if self._use_neo4j:
            # When using Neo4j, caller (RecommendationEngine / MissionService) provides categories.
            # This method is kept for interface compatibility but is not the primary path in Neo4j mode.
            return []
        mission_node = self.nodes_by_name.get(mission_name)
        if not mission_node or mission_node.get("type") != "Mission":
            return []
        mission_id = mission_node["id"]
        category_ids = self.out_edges.get(mission_id, {}).get("REQUIRES", [])
        product_ids: set = set()
        for cat_id in category_ids:
            product_ids.update(self.out_edges.get(cat_id, {}).get("HAS_PRODUCT", []))
        return [self.nodes_by_id[pid] for pid in product_ids if pid in self.nodes_by_id]

    def get_products_for_categories(self, category_names: List[str]) -> List[Dict[str, Any]]:
        """
        Bulk variant: returns Product nodes for multiple category names at once.
        This is the primary retrieval path used by RecommendationEngine in Neo4j mode.
        """
        if self._use_neo4j:
            rows = self._graph_repo.get_products_for_categories(category_names)
            return [
                {"id": r["id"], "type": "Product", "label": r.get("name", ""), "properties": r}
                for r in rows
            ]
        # Fallback: iterate categories using the existing method
        seen: set = set()
        products: List[Dict[str, Any]] = []
        for name in category_names:
            for p in self.get_products_for_category(name):
                pid = p.get("id")
                if pid and pid not in seen:
                    seen.add(pid)
                    products.append(p)
        return products

    def get_graph(self) -> Dict[str, Any]:
        """Returns the entire graph data (only available in fallback mode)."""
        return self.graph_data

    # ------------------------------------------------------------------
    # Diagnostics
    # ------------------------------------------------------------------
    def is_neo4j_active(self) -> bool:
        """Returns True if the engine is backed by Neo4j."""
        return self._use_neo4j

    def get_stats(self) -> Dict[str, Any]:
        """Returns graph statistics for diagnostics."""
        if self._use_neo4j:
            return {
                "backend": "Neo4j",
                "nodes": self._graph_repo.count_nodes(),
                "relationships": self._graph_repo.count_relationships(),
                "labels": self._graph_repo.get_labels(),
                "relationship_types": self._graph_repo.get_relationship_types(),
            }
        return {
            "backend": "graph.json",
            "nodes": len(self.graph_data.get("nodes", [])),
            "edges": len(self.graph_data.get("edges", [])),
        }


if __name__ == "__main__":
    engine = GraphEngine()
    stats = engine.get_stats()
    print("Graph Engine Initialized.")
    print(f"Backend: {stats.get('backend')}")
    if engine.is_neo4j_active():
        print(f"Nodes: {stats.get('nodes')}")
        print(f"Relationships: {stats.get('relationships')}")
        print(f"Labels: {stats.get('labels')}")
        print(f"Relationship Types: {stats.get('relationship_types')}")
    else:
        print(f"Number of nodes: {stats.get('nodes')}")
        print(f"Number of edges: {stats.get('edges')}")
