import os
import logging
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase, exceptions as neo4j_exceptions

logger = logging.getLogger("CIN.SellerGraphRepository")

class SellerGraphRepository:
    def __init__(self):
        self.uri = os.environ.get("NEO4J_URI")
        self.username = os.environ.get("NEO4J_USERNAME")
        self.password = os.environ.get("NEO4J_PASSWORD")
        self.database = os.environ.get("NEO4J_DATABASE", "neo4j")
        self.driver = None

    def _get_session(self):
        if not self.uri or not self.username or not self.password:
            raise RuntimeError("Neo4j environment variables missing.")
        if not self.driver:
            try:
                self.driver = GraphDatabase.driver(self.uri, auth=(self.username, self.password))
                self.driver.verify_connectivity()
            except Exception as e:
                logger.error(f"Failed to connect to Neo4j driver: {e}")
                raise
        return self.driver.session(database=self.database)

    def close(self):
        if self.driver:
            self.driver.close()

    def get_graph_statistics(self) -> Dict[str, Any]:
        with self._get_session() as session:
            # 1. Total nodes and relationships
            counts_query = """
            MATCH (n) WITH count(n) as nodes 
            MATCH ()-[r]->() 
            RETURN nodes, count(r) as relationships
            """
            counts_res = session.run(counts_query).single()
            nodes = counts_res["nodes"] if counts_res else 0
            rels = counts_res["relationships"] if counts_res else 0

            # 2. Node labels breakdown
            labels_res = session.run("MATCH (n) RETURN labels(n)[0] as label, count(n) as count")
            node_labels = {}
            for rec in labels_res:
                lbl = rec["label"] or "Unknown"
                node_labels[lbl] = rec["count"]

            # 3. Relationship types breakdown
            rels_res = session.run("MATCH ()-[r]->() RETURN type(r) as type, count(r) as count")
            rel_types = {}
            for rec in rels_res:
                tp = rec["type"] or "Unknown"
                rel_types[tp] = rec["count"]

            return {
                "node_count": nodes,
                "relationship_count": rels,
                "node_labels": list(node_labels.keys()),
                "relationship_types": list(rel_types.keys()),
                "products_count": node_labels.get("Product", 0),
                "brands_count": node_labels.get("Brand", 0),
                "categories_count": node_labels.get("Category", 0),
                "missions_count": node_labels.get("Mission", 0)
            }

    def get_product_graph(self, product_id: str) -> Optional[Dict[str, Any]]:
        with self._get_session() as session:
            query = """
            MATCH (p:Product {id: $product_id})
            OPTIONAL MATCH (p)-[:BELONGS_TO]->(c:Category)
            OPTIONAL MATCH (p)-[:MADE_BY]->(b:Brand)
            OPTIONAL MATCH (p)-[:USED_FOR]->(m:Mission)
            RETURN p, c.name as category, b.name as brand, collect(distinct m.name) as missions
            """
            rec = session.run(query, {"product_id": product_id}).single()
            if not rec:
                return None
            return {
                "product_id": product_id,
                "name": rec["p"].get("name"),
                "category": rec["category"],
                "brand": rec["brand"],
                "missions": rec["missions"]
            }

    def get_similar_products(self, product_id: str) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            query = """
            MATCH (p:Product {id: $product_id})-[r:SIMILAR_TO]-(s:Product)
            RETURN s.id as id, s.name as name, s.price as price, s.rating as rating, s.image_url as image_url, r.similarity_score as score
            ORDER BY score DESC LIMIT 5
            """
            result = session.run(query, {"product_id": product_id})
            return [record.data() for record in result]

    def get_complementary_products(self, product_id: str) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            query = """
            MATCH (p:Product {id: $product_id})-[:COMPLEMENTS]-(c:Product)
            RETURN c.id as id, c.name as name, c.price as price, c.rating as rating, c.image_url as image_url
            LIMIT 5
            """
            result = session.run(query, {"product_id": product_id})
            return [record.data() for record in result]

    def get_mission_products(self, mission_name: str) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            query = """
            MATCH (p:Product)-[:USED_FOR]->(m:Mission {name: $mission_name})
            RETURN p.id as id, p.name as name, p.price as price, p.rating as rating, p.image_url as image_url, p.quality_score as quality_score
            ORDER BY quality_score DESC
            """
            result = session.run(query, {"mission_name": mission_name})
            return [record.data() for record in result]

    def get_category_products(self, category: str) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            query = """
            MATCH (p:Product)-[:BELONGS_TO]->(c:Category {name: $category})
            RETURN p.id as id, p.name as name, p.price as price, p.rating as rating, p.image_url as image_url, p.quality_score as quality_score
            ORDER BY quality_score DESC
            """
            result = session.run(query, {"category": category})
            return [record.data() for record in result]

    def get_brand_products(self, brand: str) -> List[Dict[str, Any]]:
        with self._get_session() as session:
            query = """
            MATCH (p:Product)-[:MADE_BY]->(b:Brand {name: $brand})
            RETURN p.id as id, p.name as name, p.price as price, p.rating as rating, p.image_url as image_url, p.quality_score as quality_score
            ORDER BY quality_score DESC
            """
            result = session.run(query, {"brand": brand})
            return [record.data() for record in result]
