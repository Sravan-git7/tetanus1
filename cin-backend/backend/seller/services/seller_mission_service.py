import time
import logging
import json
import os
from typing import List, Dict, Any, Tuple
from backend.seller.repositories.db_connection import query_db
from backend.seller.repositories.seller_graph_repository import SellerGraphRepository

logger = logging.getLogger("CIN.SellerMissionService")

class SellerMissionService:
    def __init__(self):
        self.graph_repo = SellerGraphRepository()

    def get_missions(self) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        start_time = time.time()
        
        # 1. SQL query: Fetch missions and category mappings
        sql_start = time.time()
        missions = query_db("SELECT id, mission_name, raw_text, decomposed_summary, budget_estimate, status, created_at FROM missions")
        mappings = query_db("""
            SELECT mc.mission_id, c.name as category_name, mc.priority 
            FROM mission_categories mc 
            JOIN categories c ON mc.category_id = c.id
        """)
        sql_time = (time.time() - sql_start) * 1000
        
        # Group mappings by mission_id
        mission_cats = {}
        for m in mappings:
            mid = m["mission_id"]
            if mid not in mission_cats:
                mission_cats[mid] = []
            mission_cats[mid].append({
                "category": m["category_name"],
                "priority": m["priority"]
            })
            
        # 2. Neo4j query: Fetch candidate counts for all missions
        neo_start = time.time()
        counts_res = []
        try:
            with self.graph_repo._get_session() as session:
                res = session.run("MATCH (p:Product)-[:USED_FOR]->(m:Mission) RETURN m.name as name, count(p) as count")
                counts_res = [r.data() for r in res]
        except Exception as e:
            logger.error(f"Failed to get Neo4j mission candidate counts: {e}")
        neo_time = (time.time() - neo_start) * 1000
        
        counts_map = {r["name"]: r["count"] for r in counts_res}
        
        # 3. Load mission knowledge JSON
        knowledge_map = {}
        try:
            k_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ai", "knowledge", "current", "mission_knowledge.json"))
            if os.path.exists(k_path):
                with open(k_path, encoding="utf-8") as f:
                    raw_k = json.load(f)
                k_list = raw_k.get("missions", []) if isinstance(raw_k, dict) else raw_k
                for m_k in k_list:
                    knowledge_map[m_k["mission_name"]] = m_k
        except Exception as e:
            logger.error(f"Failed to load mission_knowledge.json: {e}")
            
        data = []
        for m in missions:
            m_name = m["mission_name"]
            mid = m["id"]
            cats = mission_cats.get(mid, [])
            
            k_info = knowledge_map.get(m_name, {})
            essential = k_info.get("priority_products", [])
            optional = k_info.get("alternative_products", [])
            priority = k_info.get("priority", "NORMAL")
            
            data.append({
                "mission_id": mid,
                "mission_name": m_name,
                "raw_text": m["raw_text"],
                "decomposed_summary": m["decomposed_summary"],
                "budget_estimate": float(m["budget_estimate"]) if m["budget_estimate"] else None,
                "status": m["status"],
                "created_at": m["created_at"].isoformat() if hasattr(m["created_at"], "isoformat") else str(m["created_at"]),
                "supported_categories": [c["category"] for c in cats],
                "candidate_products_count": counts_map.get(m_name, 0),
                "coverage": round(len(cats) / 3.0, 2) if len(cats) > 0 else 0.0,
                "priority": priority,
                "essential_products": essential,
                "optional_products": optional
            })
            
        exec_time = (time.time() - start_time) * 1000
        logger.info(
            f"Missions list loaded. Count: {len(data)}. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms, Neo4j: {neo_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": round(neo_time, 2)
        }
        
        return data, metadata
