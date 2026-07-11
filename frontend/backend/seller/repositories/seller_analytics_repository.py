from typing import Dict, Any
from backend.seller.repositories.db_connection import query_db

class SellerAnalyticsRepository:
    def get_analytics(self) -> Dict[str, Any]:
        prod_cat = query_db("""
            SELECT c.name as category, count(p.id) as product_count
            FROM products p
            JOIN categories c ON p.category_id = c.id
            GROUP BY c.name
            ORDER BY product_count DESC
        """)
        
        inv_dist = query_db("""
            SELECT status, count(*) as count, coalesce(sum(stock_count), 0) as total_stock
            FROM inventory
            GROUP BY status
        """)
        
        top_brands = query_db("""
            SELECT brand, count(id) as product_count, round(avg(rating)::numeric, 2) as avg_rating, sum(review_count) as total_reviews
            FROM products
            WHERE brand IS NOT NULL AND brand != 'Generic'
            GROUP BY brand
            ORDER BY total_reviews DESC, avg_rating DESC
            LIMIT 10
        """)
        
        top_cats = query_db("""
            SELECT c.name as category, count(p.id) as product_count, round(avg(p.price)::numeric, 2) as avg_price
            FROM products p
            JOIN categories c ON p.category_id = c.id
            GROUP BY c.name
            ORDER BY product_count DESC
            LIMIT 10
        """)
        
        avg_ratings = query_db("""
            SELECT c.name as category, round(avg(p.rating)::numeric, 2) as avg_rating
            FROM products p
            JOIN categories c ON p.category_id = c.id
            GROUP BY c.name
            ORDER BY avg_rating DESC
        """)
        
        avg_quality = query_db("""
            SELECT c.name as category, round(avg(p.quality_score)::numeric, 2) as avg_quality
            FROM products p
            JOIN categories c ON p.category_id = c.id
            GROUP BY c.name
            ORDER BY avg_quality DESC
        """)
        
        mission_dist = query_db("""
            SELECT m.mission_name, count(mc.id) as category_count, round(avg(m.budget_estimate)::numeric, 2) as avg_budget
            FROM missions m
            LEFT JOIN mission_categories mc ON m.id = mc.mission_id
            GROUP BY m.mission_name, m.budget_estimate
            ORDER BY category_count DESC
        """)
        
        return {
            "products_per_category": [dict(r) for r in prod_cat],
            "inventory_distribution": [dict(r) for r in inv_dist],
            "top_brands": [dict(r) for r in top_brands],
            "top_categories": [dict(r) for r in top_cats],
            "average_ratings": [dict(r) for r in avg_ratings],
            "average_quality": [dict(r) for r in avg_quality],
            "mission_distribution": [dict(r) for r in mission_dist]
        }
