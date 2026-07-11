import time
import logging
from typing import Dict, Any, Tuple
from backend.seller.repositories.seller_analytics_repository import SellerAnalyticsRepository

logger = logging.getLogger("CIN.SellerAnalyticsService")

class SellerAnalyticsService:
    def __init__(self):
        self.repo = SellerAnalyticsRepository()

    def get_analytics(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        start_time = time.time()
        
        sql_start = time.time()
        data = self.repo.get_analytics()
        sql_time = (time.time() - sql_start) * 1000
        
        exec_time = (time.time() - start_time) * 1000
        
        logger.info(
            f"Business analytics loaded. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": 0.0
        }
        
        return data, metadata
