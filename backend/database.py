from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Get database connection string from environment
# Default to SQLite for easy testing (no server setup required)
# To use PostgreSQL, set: DATABASE_URL=postgresql://username:password@localhost:5432/goodstewards
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./backend/goodstewards.db")

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
