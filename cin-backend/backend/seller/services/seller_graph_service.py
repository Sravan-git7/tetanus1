import time
import logging
from typing import Dict, Any, Tuple
from fastapi import HTTPException
from backend.seller.repositories.seller_graph_repository import SellerGraphRepository

logger = logging.getLogger("CIN.SellerGraphService")

class SellerGraphService:
    def __init__(self):
        self.graph_repo = SellerGraphRepository()

    def get_network_statistics(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        start_time = time.time()
        
        neo_start = time.time()
        try:
            stats = self.graph_repo.get_graph_statistics()
        except Exception as e:
            logger.error(f"Failed to fetch Neo4j network statistics: {e}")
            stats = {
                "node_count": 0,
                "relationship_count": 0,
                "node_labels": [],
                "relationship_types": [],
                "products_count": 0,
                "brands_count": 0,
                "categories_count": 0,
                "missions_count": 0
            }
        neo_time = (time.time() - neo_start) * 1000
        
        exec_time = (time.time() - start_time) * 1000
        
        logger.info(
            f"Network statistics loaded. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (Neo4j: {neo_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": 0.0,
            "neo4j_query_time_ms": round(neo_time, 2)
        }
        
        return stats, metadata

    def get_product_graph(self, product_id: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        start_time = time.time()
        
        neo_start = time.time()
        try:
            graph_data = self.graph_repo.get_product_graph(product_id)
        except Exception as e:
            logger.error(f"Failed to fetch Neo4j product graph details: {e}")
            graph_data = None
        neo_time = (time.time() - neo_start) * 1000
        
        if not graph_data:
            graph_data = {
                "product_id": product_id,
                "name": "Product Graph Information Unavailable",
                "category": None,
                "brand": None,
                "missions": []
            }
            
        exec_time = (time.time() - start_time) * 1000
        
        logger.info(
            f"Product graph loaded for {product_id}. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (Neo4j: {neo_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": 0.0,
            "neo4j_query_time_ms": round(neo_time, 2)
        }
        
        return graph_data, metadata
