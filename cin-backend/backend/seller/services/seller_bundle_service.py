import time
import logging
import json
import os
import random
from typing import List, Dict, Any, Tuple
from fastapi import HTTPException
from backend.seller.repositories.db_connection import query_db
from backend.seller.repositories.seller_graph_repository import SellerGraphRepository

logger = logging.getLogger("CIN.SellerBundleService")

class SellerBundleService:
    def __init__(self):
        self.graph_repo = SellerGraphRepository()

    def get_bundles(self) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        start_time = time.time()
        
        # 1. Load bundles from bundle_knowledge.json
        bundles_list = []
        k_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ai", "knowledge", "current", "bundle_knowledge.json"))
        try:
            if os.path.exists(k_path):
                with open(k_path, encoding="utf-8") as f:
                    raw_b = json.load(f)
                bundles_list = raw_b.get("bundles", []) if isinstance(raw_b, dict) else raw_b
        except Exception as e:
            logger.error(f"Failed to load bundle_knowledge.json: {e}")

        # 2. Gather all product names to avoid N+1 queries
        product_names = set()
        for b in bundles_list:
            for p_name in b.get("products", []):
                product_names.add(p_name)
                
        # 3. Query PostgreSQL to get product details (price, rating, category, etc.)
        sql_start = time.time()
        prod_map = {}
        if product_names:
            q = """
            SELECT p.id, p.name, p.brand, p.price, p.rating, p.quality_score, p.image_url, c.name as category
            FROM products p
            JOIN categories c ON p.category_id = c.id
            WHERE p.name IN %s
            """
            rows = query_db(q, (tuple(product_names),))
            prod_map = {r["name"]: r for r in rows}
        sql_time = (time.time() - sql_start) * 1000

        # 4. Map back to bundles
        data = []
        for b in bundles_list:
            b_products = []
            total_price = 0.0
            categories = set()
            
            for p_name in b.get("products", []):
                p_details = prod_map.get(p_name)
                if p_details:
                    b_products.append({
                        "product_id": p_details["id"],
                        "name": p_details["name"],
                        "brand": p_details["brand"],
                        "price": float(p_details["price"]),
                        "rating": float(p_details["rating"]) if p_details["rating"] else None,
                        "quality_score": float(p_details["quality_score"]) if p_details["quality_score"] else None,
                        "image_url": p_details["image_url"],
                        "category": p_details["category"]
                    })
                    total_price += float(p_details["price"])
                    categories.add(p_details["category"])
            
            coverage = round(len(categories) / 3.0, 2) if len(categories) > 0 else 0.0
            data.append({
                "bundle_name": b.get("bundle_name", b.get("name", "Unnamed Bundle")),
                "products": b_products,
                "coverage": min(coverage, 1.0),
                "readiness": 1.0 if len(b_products) >= 3 else 0.7,
                "estimated_cost": round(total_price, 2)
            })

        exec_time = (time.time() - start_time) * 1000
        logger.info(
            f"Bundles loaded. Count: {len(data)}. Status: success. "
            f"Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms)"
        )
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": 0.0
        }
        
        return data, metadata

    def generate_dynamic_bundle(self, mission_name: str, budget: float) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        start_time = time.time()
        
        # 1. Fetch candidate products from Neo4j (USED_FOR relationship)
        neo_start = time.time()
        try:
            candidates = self.graph_repo.get_mission_products(mission_name)
        except Exception as e:
            logger.error(f"Neo4j failed during dynamic bundle generation: {e}")
            candidates = []
        neo_time = (time.time() - neo_start) * 1000
        
        if not candidates:
            exec_time = (time.time() - start_time) * 1000
            bundle_data = {
                "bundle_name": f"{mission_name} Custom Pack",
                "products": [],
                "total_cost": 0.0,
                "coverage": 0.0,
                "readiness": 0.0
            }
            metadata = {
                "execution_time_ms": round(exec_time, 2),
                "postgres_query_time_ms": 0.0,
                "neo4j_query_time_ms": round(neo_time, 2)
            }
            return bundle_data, metadata

        # 2. SQL query: Fetch categories and specs for these products
        sql_start = time.time()
        product_ids = [c["id"] for c in candidates]
        q = """
        SELECT p.id, p.name, p.brand, p.price, p.rating, p.quality_score, p.image_url, c.name as category
        FROM products p
        JOIN categories c ON p.category_id = c.id
        WHERE p.id IN %s
        """
        rows = query_db(q, (tuple(product_ids),))
        sql_time = (time.time() - sql_start) * 1000
        
        p_details_map = {r["id"]: r for r in rows}

        # 3. Dynamic Bundle Selection algorithm:
        # We want to select complement products from different categories that fit within the budget, starting with essential categories.
        # Let's sort candidate products by quality score descending
        sorted_candidates = []
        for c in candidates:
            p_det = p_details_map.get(c["id"])
            if p_det:
                sorted_candidates.append(p_det)
                
        sorted_candidates.sort(key=lambda x: -x["quality_score"])

        selected_products = []
        current_cost = 0.0
        selected_categories = set()

        for p in sorted_candidates:
            price = float(p["price"])
            cat = p["category"]
            
            # Allow at most 1 product per category to ensure diversity
            if cat in selected_categories:
                continue
                
            if current_cost + price <= budget:
                selected_products.append(p)
                current_cost += price
                selected_categories.add(cat)
                
            if len(selected_products) >= 5: # limit to maximum of 5 products per bundle
                break

        # Fallback: if empty, take the single cheapest product
        if not selected_products and sorted_candidates:
            cheapest = min(sorted_candidates, key=lambda x: float(x["price"]))
            selected_products.append(cheapest)
            current_cost = float(cheapest["price"])

        coverage = round(len(selected_categories) / 3.0, 2) if len(selected_categories) > 0 else 0.0
        readiness = 1.0 if len(selected_products) >= 3 else 0.6
        
        exec_time = (time.time() - start_time) * 1000
        logger.info(
            f"Dynamic bundle generated for mission: {mission_name} under budget ₹{budget}. "
            f"Status: success. Execution Time: {exec_time:.2f}ms (SQL: {sql_time:.2f}ms, Neo4j: {neo_time:.2f}ms)"
        )
        
        bundle_data = {
            "bundle_name": f"{mission_name} Custom Pack",
            "products": selected_products,
            "total_cost": round(current_cost, 2),
            "coverage": min(coverage, 1.0),
            "readiness": readiness
        }
        
        metadata = {
            "execution_time_ms": round(exec_time, 2),
            "postgres_query_time_ms": round(sql_time, 2),
            "neo4j_query_time_ms": round(neo_time, 2)
        }
        
        return bundle_data, metadata
