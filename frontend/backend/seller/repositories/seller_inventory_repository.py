from typing import Dict, Any
from backend.seller.repositories.db_connection import query_db

class SellerInventoryRepository:
    def get_inventory_summary(self) -> Dict[str, Any]:
        q = """
        SELECT
            coalesce(sum(stock_count), 0) as total_inventory,
            count(CASE WHEN status = 'in_stock' THEN 1 END) as in_stock,
            count(CASE WHEN status = 'low_stock' THEN 1 END) as low_stock,
            count(CASE WHEN status = 'out_of_stock' THEN 1 END) as out_of_stock
        FROM inventory
        """
        row = query_db(q, one=True)
        
        cat_q = """
        SELECT c.name as category, coalesce(sum(i.stock_count), 0) as stock_count, count(p.id) as product_count
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        GROUP BY c.name
        ORDER BY stock_count DESC
        """
        cat_rows = query_db(cat_q)
        
        brand_q = """
        SELECT p.brand, coalesce(sum(i.stock_count), 0) as stock_count
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        WHERE p.brand IS NOT NULL AND p.brand != 'Generic'
        GROUP BY p.brand
        ORDER BY stock_count DESC
        LIMIT 10
        """
        brand_rows = query_db(brand_q)
        
        return {
            "total_inventory": int(row["total_inventory"]),
            "in_stock": int(row["in_stock"]),
            "low_stock": int(row["low_stock"]),
            "out_of_stock": int(row["out_of_stock"]),
            "inventory_by_category": [dict(r) for r in cat_rows],
            "inventory_by_brand": [dict(r) for r in brand_rows]
        }
