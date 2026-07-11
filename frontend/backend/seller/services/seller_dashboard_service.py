import time
import logging
from typing import Dict, Any, Tuple
from backend.seller.repositories.seller_dashboard_repository import SellerDashboardRepository
from backend.seller.repositories.seller_graph_repository import SellerGraphRepository

logger = logging.getLogger("CIN.SellerDashboardService")

class SellerDashboardService:
    def __init__(self):
        self.db_repo = SellerDashboardRepository()
        self.graph_repo = SellerGraphRepository()

    def get_dashboard_overview(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        start_time = time.time()
        
        # Fetch Postgres Overview
        sql_start = time.time()
        sql_metrics = self.db_repo.get_overview_metrics()
        sql_time = (time.time() - sql_start) * 1000
        
        # Fetch Neo4j Overview
        neo_start = time.time()
        try:
            graph_stats = self.graph_repo.get_graph_statistics()
        except Exception as e:
            logger.error(f"Failed to get Neo4j statistics: {e}")
            graph_stats = {
                "node_count": 0,
                "relationship_count": 0
            }
        neo_time = (time.time() - neo_start) * 1000
        
        exec_time = (time.time() - start_time) * 1000
        
        data = {**sql_metrics}
        data["graph_nodes"] = graph_stats.get("node_count", 0)
        data["graph_relationships"] = graph_stats.get("relationship_count", 0)
        
        logger.info(
            f"Dashboard Overview loaded. Status: success. Rows: 1. "
            f"Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms, Neo4j: {neo_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": round(neo_time, 2)
        }
        
        return data, metadata

    def get_products(
        self,
        page: int,
        limit: int,
        search: str = None,
        category: str = None,
        brand: str = None,
        min_price: float = None,
        max_price: float = None,
        inventory_status: str = None
    ) -> Tuple[list, int, dict]:
        start_time = time.time()
        
        sql_start = time.time()
        products, total_count = self.db_repo.get_products(
            page=page, limit=limit, search=search, category=category, brand=brand,
            min_price=min_price, max_price=max_price, inventory_status=inventory_status
        )
        sql_time = (time.time() - sql_start) * 1000
        
        exec_time = (time.time() - start_time) * 1000
        logger.info(f"Products catalog loaded. Count: {len(products)}/{total_count}. Execution Time: {exec_time:.2f}ms")
        
        metadata = {
            "page": page,
            "limit": limit,
            "total_count": total_count,
            "total_pages": (total_count + limit - 1) // limit if limit > 0 else 1,
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2)
        }
        
        return products, total_count, metadata

    def get_product_details(self, product_id: str) -> Tuple[dict, dict]:
        start_time = time.time()
        from fastapi import HTTPException
        
        # 1. Fetch from Postgres
        sql_start = time.time()
        prod = self.db_repo.get_product_by_id(product_id)
        sql_time = (time.time() - sql_start) * 1000
        
        if not prod:
            raise HTTPException(status_code=404, detail=f"Product with ID '{product_id}' not found.")
            
        # 2. Fetch from Neo4j
        neo_start = time.time()
        similar = []
        complements = []
        missions = []
        try:
            similar = self.graph_repo.get_similar_products(product_id)
            complements = self.graph_repo.get_complementary_products(product_id)
            graph_info = self.graph_repo.get_product_graph(product_id)
            if graph_info:
                missions = graph_info.get("missions", [])
        except Exception as e:
            logger.error(f"Neo4j queries failed for product {product_id}: {e}")
        neo_time = (time.time() - neo_start) * 1000
        
        data = {**prod}
        data["similar_products"] = similar
        data["complementary_products"] = complements
        data["supported_missions"] = missions
        
        exec_time = (time.time() - start_time) * 1000
        logger.info(f"Product details loaded for {product_id}. Execution Time: {exec_time:.2f}ms")
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": round(neo_time, 2)
        }
        
        return data, metadata

