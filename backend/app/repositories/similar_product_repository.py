from typing import List, Dict, Any
from sqlalchemy import text
from app.database.session import SessionLocal

class SimilarProductRepository:
    """
    Similar Product Repository for Commerce Intelligence Network.
    Reads similarities from Supabase PostgreSQL using SQLAlchemy.
    Contains strictly no business logic.
    """

    def get_similar_products(self, product_id: str) -> List[Dict[str, Any]]:
        """Fetch all similar product mappings for a specific product."""
        query = text("SELECT * FROM similar_products WHERE product_id::text = :product_id")
        with SessionLocal() as db:
            result = db.execute(query, {"product_id": product_id}).mappings().all()
            return [dict(r) for r in result]

if __name__ == "__main__":
    print("Testing SimilarProductRepository Connection to Supabase...")
    try:
        query = text("SELECT COUNT(*) FROM similar_products")
        with SessionLocal() as db:
            count = db.execute(query).scalar()
        print(f"Success! similar_products table has {count} rows.")
    except Exception as e:
        print(f"Repository test failed: {type(e).__name__}: {e}")
