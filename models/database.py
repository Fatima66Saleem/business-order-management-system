import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load current .env values even when the development server reloads modules.
load_dotenv(override=True)

# ---------------------------------------------------------
# MySQL connection details
# Format: mysql+mysqlconnector://<username>:<password>@<host>:<port>/<database_name>
# ---------------------------------------------------------
DB_PASSWORD = os.getenv("DB_PASSWORD")
DATABASE_URL = f"mysql+mysqlconnector://root:{DB_PASSWORD}@127.0.0.1:3306/uzfa_creations_db"

# Engine creates the actual connection with MySQL
engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,
    pool_recycle=280,
)  # Keep long-running FastAPI connections healthy with MySQL.

# Session = a conversation with the database (insert, update, delete, etc.)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = all SQLAlchemy models inherit from this base class
Base = declarative_base()


def get_db_session():
    """Returns a new session whenever we need to work with the database."""
    db = SessionLocal()
    try:
        return db
    except Exception:
        db.close()
        raise