import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# .env file se environment variables load karna
load_dotenv()

# ---------------------------------------------------------
# MySQL connection details
# Password ab .env file se aa raha hai, code mein hardcoded nahi
# ---------------------------------------------------------
DB_PASSWORD = os.getenv("DB_PASSWORD")
DATABASE_URL = f"mysql+mysqlconnector://root:{DB_PASSWORD}@127.0.0.1:3306/uzfa_creations_db"

# Engine = MySQL ke sath actual connection banata hai
engine = create_engine(DATABASE_URL, echo=True)

# Session = database ke sath "conversation" (add, query, commit karne ke liye)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = tamam SQLAlchemy models isi se inherit karenge
Base = declarative_base()


def get_db_session():
    """Har baar naya session deta hai jab database se kaam karna ho."""
    db = SessionLocal()
    try:
        return db
    except Exception:
        db.close()
        raise