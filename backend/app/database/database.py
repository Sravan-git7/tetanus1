import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Read DATABASE_URL from .env
DATABASE_URL = os.getenv("DATABASE_URL")

# If the URL starts with "postgres://", automatically convert it to "postgresql+psycopg2://"
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
# Catch general postgresql:// connections to ensure psycopg2 is used explicitly
elif DATABASE_URL and DATABASE_URL.startswith("postgresql://") and "psycopg2" not in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

# Keep the existing Engine structure
engine = None
if DATABASE_URL:
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        future=True
    )

if __name__ == "__main__":
    if not DATABASE_URL:
        print("Error: DATABASE_URL environment variable is not set in .env.")
    else:
        try:
            with engine.connect() as connection:
                # Basic connection test
                connection.execute(text("SELECT 1")).fetchone()
                print("✓ Supabase connection successful.")
                
                # Execute additional verification queries
                db_name = connection.execute(text("SELECT current_database();")).scalar()
                print(f"Current Database: {db_name}")
                
                pg_version = connection.execute(text("SELECT version();")).scalar()
                print(f"PostgreSQL Version: {pg_version}")
                
                # Check products table
                try:
                    count = connection.execute(text("SELECT COUNT(*) FROM products;")).scalar()
                    print(f"Products table exists. Row count: {count}")
                except Exception as _table_e:
                    print("Products table does not exist yet (or could not be queried).")
                    
        except Exception as e:
            # Print the full SQLAlchemy exception without crashing unexpectedly
            print(f"Connection failed:\n{type(e).__name__}: {e}")
