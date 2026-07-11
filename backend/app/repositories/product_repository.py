import os
from typing import List, Dict, Any, Optional
from sqlalchemy import text
from app.database.session import SessionLocal

class ProductRepository:
    """
    Product Repository for Commerce Intelligence Network.
    Reads product information from Supabase PostgreSQL using SQLAlchemy.
    Contains strictly no business logic.
    """

    def get_product_by_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a single product by its ID."""
        query = text("SELECT * FROM products WHERE id::text = :product_id LIMIT 1")
        with SessionLocal() as db:
            result = db.execute(query, {"product_id": product_id}).mappings().first()
            return dict(result) if result else None

    def get_products_by_category_ids(self, category_ids: List[str]) -> List[Dict[str, Any]]:
        """Fetch all products belonging to a list of category IDs."""
        if not category_ids:
            return []
        
        # Using PostgreSQL ANY() syntax to handle array matching seamlessly via psycopg2
        query = text("SELECT * FROM products WHERE category_id::text = ANY(:category_ids)")
        with SessionLocal() as db:
            result = db.execute(query, {"category_ids": category_ids}).mappings().all()
            return [dict(r) for r in result]

    def get_products_by_ids(self, product_ids: List[str]) -> List[Dict[str, Any]]:
        """Fetch a batch of products by their IDs."""
        if not product_ids:
            return []
            
        query = text("SELECT * FROM products WHERE id::text = ANY(:product_ids)")
        with SessionLocal() as db:
            result = db.execute(query, {"product_ids": product_ids}).mappings().all()
            return [dict(r) for r in result]

    def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Search products by name or description using ILIKE."""
        query = text("SELECT * FROM products WHERE name ILIKE :search OR description ILIKE :search")
        search_pattern = f"%{search_term}%"
        with SessionLocal() as db:
            result = db.execute(query, {"search": search_pattern}).mappings().all()
            return [dict(r) for r in result]

    def get_similar_products(self, product_id: str) -> List[Dict[str, Any]]:
        """Fetch similar products using a hypothetical similar_products mapping table."""
        query = text("""
            SELECT p.*
            FROM products p
            JOIN similar_products sp ON p.id = sp.similar_product_id
            WHERE sp.product_id::text = :product_id
        """)
        try:
            with SessionLocal() as db:
                result = db.execute(query, {"product_id": product_id}).mappings().all()
                return [dict(r) for r in result]
        except Exception:
            # Fallback if table doesn't exist to prevent crashing
            return []

if __name__ == "__main__":
    print("Testing ProductRepository Connection to Supabase...")
    repo = ProductRepository()
    try:
        # Test retrieving products by category
        products = repo.get_products_by_category_ids(["c1", "c2", "furniture"])
        print(f"Success! Retrieved {len(products)} products from Supabase.")
    except Exception as e:
        print(f"Repository test failed: {type(e).__name__}: {e}")
