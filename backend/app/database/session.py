from sqlalchemy.orm import sessionmaker
from app.database.database import engine

# Create the SessionLocal factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    future=True
)

def get_db():
    """
    Dependency helper function to generate and yield a database session.
    Ensures that the session is closed automatically after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
