import time
import logging
from typing import List, Dict, Any, Tuple
from backend.seller.repositories.db_connection import query_db

logger = logging.getLogger("CIN.SellerEventsService")

class SellerEventsService:
    def get_recent_events(self) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        start_time = time.time()
        
        sql_start = time.time()
        q = """
        SELECT e.id, e.product_id, p.name as product_name, p.brand, e.event_type, e.event_value, e.triggered_at
        FROM events e
        LEFT JOIN products p ON e.product_id = p.id
        ORDER BY e.triggered_at DESC
        LIMIT 50
        """
        rows = query_db(q)
        sql_time = (time.time() - sql_start) * 1000
        
        data = []
        for r in rows:
            data.append({
                "event_id": r["id"],
                "product_id": r["product_id"],
                "product_name": r["product_name"] or "System Action",
                "brand": r["brand"] or "System",
                "event_type": r["event_type"],
                "event_value": r["event_value"],
                "triggered_at": r["triggered_at"].isoformat() if hasattr(r["triggered_at"], "isoformat") else str(r["triggered_at"])
            })
            
        exec_time = (time.time() - start_time) * 1000
        
        logger.info(
            f"Recent events loaded. Count: {len(data)}. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": 0.0
        }
        
        return data, metadata
