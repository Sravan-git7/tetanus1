import time
import logging
from typing import Dict, Any, Tuple
from backend.seller.repositories.seller_inventory_repository import SellerInventoryRepository

logger = logging.getLogger("CIN.SellerInventoryService")

class SellerInventoryService:
    def __init__(self):
        self.repo = SellerInventoryRepository()

    def get_inventory_dashboard(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        start_time = time.time()
        
        sql_start = time.time()
        data = self.repo.get_inventory_summary()
        sql_time = (time.time() - sql_start) * 1000
        
        exec_time = (time.time() - start_time) * 1000
        
        logger.info(
            f"Inventory Dashboard loaded. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2)
        }
        
        return data, metadata
