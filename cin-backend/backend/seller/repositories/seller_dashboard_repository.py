from typing import Dict, Any
from backend.seller.repositories.db_connection import query_db

class SellerDashboardRepository:
    def get_overview_metrics(self) -> Dict[str, Any]:
        q = """
        SELECT
            (SELECT count(*) FROM products) as total_products,
            (SELECT count(*) FROM categories) as total_categories,
            (SELECT count(DISTINCT brand) FROM products) as total_brands,
            (SELECT count(*) FROM missions) as total_missions,
            (SELECT coalesce(avg(rating), 0.0) FROM products) as avg_rating,
            (SELECT coalesce(avg(quality_score), 0.0) FROM products) as avg_quality
        """
        row = query_db(q, one=True)
        
        health_q = """
        SELECT status, count(*) as count 
        FROM inventory 
        GROUP BY status
        """
        health_rows = query_db(health_q)
        health = {"in_stock": 0, "low_stock": 0, "out_of_stock": 0}
        for hr in health_rows:
            st = str(hr["status"]).lower()
            if st in health:
                health[st] = hr["count"]
            
        top_cats = query_db("""
            SELECT c.name as category, count(p.id) AS product_count 
            FROM products p 
            JOIN categories c ON p.category_id = c.id 
            GROUP BY c.name 
            ORDER BY product_count DESC LIMIT 5
        """)
        
        top_brands = query_db("""
            SELECT brand, count(*) AS product_count 
            FROM products 
            WHERE brand IS NOT NULL AND brand != 'Generic'
            GROUP BY brand 
            ORDER BY product_count DESC LIMIT 5
        """)
        
        return {
            "total_products": int(row["total_products"]),
            "total_categories": int(row["total_categories"]),
            "total_brands": int(row["total_brands"]),
            "total_missions": int(row["total_missions"]),
            "average_rating": round(float(row["avg_rating"]), 2),
            "average_quality_score": round(float(row["avg_quality"]), 2),
            "inventory_health": health,
            "top_categories": [dict(r) for r in top_cats],
            "top_brands": [dict(r) for r in top_brands]
        }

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
    ) -> tuple:
        offset = (page - 1) * limit
        where_clauses = ["1=1"]
        params = []

        if search:
            where_clauses.append("(p.name ILIKE %s OR p.description ILIKE %s)")
            params.extend([f"%{search}%", f"%{search}%"])
        if category:
            where_clauses.append("c.name = %s")
            params.append(category)
        if brand:
            where_clauses.append("p.brand = %s")
            params.append(brand)
        if min_price is not None:
            where_clauses.append("p.price >= %s")
            params.append(min_price)
        if max_price is not None:
            where_clauses.append("p.price <= %s")
            params.append(max_price)
        if inventory_status:
            where_clauses.append("i.status = %s")
            params.append(inventory_status.upper())

        where_str = " AND ".join(where_clauses)
        
        # Count total matches
        count_q = f"""
        SELECT count(p.id) as count
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE {where_str}
        """
        count_row = query_db(count_q, tuple(params), one=True)
        total_count = count_row["count"] if count_row else 0

        # Fetch paginated rows
        data_q = f"""
        SELECT 
            p.id, p.name, p.brand, p.price, p.rating, p.review_count, p.quality_score, p.image_url, p.product_url,
            c.name as category,
            i.stock_count, i.status as inventory_status
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE {where_str}
        ORDER BY p.quality_score DESC, p.name ASC
        LIMIT %s OFFSET %s
        """
        params.extend([limit, offset])
        rows = query_db(data_q, tuple(params))
        
        return [dict(r) for r in rows], total_count

    def get_product_by_id(self, product_id: str) -> dict:
        q = """
        SELECT p.id, p.name, p.brand, p.price, p.rating, p.review_count, p.quality_score, p.image_url, p.product_url, p.description, p.specifications,
               c.name as category,
               i.stock_count, i.status as inventory_status
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN inventory i ON p.id = i.product_id
        WHERE p.id = %s
        """
        row = query_db(q, (product_id,), one=True)
        return dict(row) if row else None

