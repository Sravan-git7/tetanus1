from typing import List, Dict, Any, Optional
from sqlalchemy import text
from app.database.session import SessionLocal

class CategoryRepository:
    """
    Category Repository for Commerce Intelligence Network.
    Reads category information from Supabase PostgreSQL using SQLAlchemy.
    Contains strictly no business logic.
    """

    def get_category_by_id(self, category_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a single category by its ID."""
        query = text("SELECT * FROM categories WHERE id::text = :category_id LIMIT 1")
        with SessionLocal() as db:
            result = db.execute(query, {"category_id": category_id}).mappings().first()
            return dict(result) if result else None
            
    def get_all_categories(self) -> List[Dict[str, Any]]:
        """Fetch all categories."""
        query = text("SELECT * FROM categories")
        with SessionLocal() as db:
            result = db.execute(query).mappings().all()
            return [dict(r) for r in result]

if __name__ == "__main__":
    print("Testing CategoryRepository Connection to Supabase...")
    repo = CategoryRepository()
    try:
        categories = repo.get_all_categories()
        print(f"Success! Retrieved {len(categories)} categories from Supabase.")
    except Exception as e:
        print(f"Repository test failed: {type(e).__name__}: {e}")
