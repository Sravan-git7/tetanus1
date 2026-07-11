from typing import Dict, Any, Optional
from sqlalchemy import text
from app.database.session import SessionLocal

class InventoryRepository:
    """
    Inventory Repository for Commerce Intelligence Network.
    Reads inventory information from Supabase PostgreSQL using SQLAlchemy.
    Contains strictly no business logic.
    """

    def get_inventory_by_product_id(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Fetch inventory details for a specific product."""
        query = text("SELECT * FROM inventory WHERE product_id::text = :product_id LIMIT 1")
        with SessionLocal() as db:
            result = db.execute(query, {"product_id": product_id}).mappings().first()
            return dict(result) if result else None

if __name__ == "__main__":
    print("Testing InventoryRepository Connection to Supabase...")
    try:
        query = text("SELECT COUNT(*) FROM inventory")
        with SessionLocal() as db:
            count = db.execute(query).scalar()
        print(f"Success! Inventory table has {count} rows.")
    except Exception as e:
        print(f"Repository test failed: {type(e).__name__}: {e}")
