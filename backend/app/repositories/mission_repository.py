from typing import List, Dict, Any, Optional
from sqlalchemy import text
from app.database.session import SessionLocal

class MissionRepository:
    """
    Mission Repository for Commerce Intelligence Network.
    Reads user missions from Supabase PostgreSQL using SQLAlchemy.
    Contains strictly no business logic.
    """

    def get_mission_by_id(self, mission_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a single mission by its ID."""
        query = text("SELECT * FROM missions WHERE id::text = :mission_id LIMIT 1")
        with SessionLocal() as db:
            result = db.execute(query, {"mission_id": mission_id}).mappings().first()
            return dict(result) if result else None
            
    def get_missions_by_user_id(self, user_id: str) -> List[Dict[str, Any]]:
        """Fetch all missions for a specific user."""
        query = text("SELECT * FROM missions WHERE user_id::text = :user_id")
        with SessionLocal() as db:
            result = db.execute(query, {"user_id": user_id}).mappings().all()
            return [dict(r) for r in result]

if __name__ == "__main__":
    print("Testing MissionRepository Connection to Supabase...")
    try:
        query = text("SELECT COUNT(*) FROM missions")
        with SessionLocal() as db:
            count = db.execute(query).scalar()
        print(f"Success! Missions table has {count} rows.")
    except Exception as e:
        print(f"Repository test failed: {type(e).__name__}: {e}")
