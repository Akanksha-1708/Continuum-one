import os

# SQLAlchemy python lib used to interact with db used to create engine and sessionmaker
from sqlalchemy import create_engine
# db table to python classes mapping-declarative base
# create db sessions-sessionmaker
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Get database URL from environment or use SQLite by default
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./continuum.db")

# Create database engine
engine = create_engine(
    DATABASE_URL,
    # Allow SQLite connections to be used across different threads
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

# Create a session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)

# Base class for all database models
class Base(DeclarativeBase):
    pass

# Provide a database session for each request
def get_db():
    # Create a new database session
    db = SessionLocal()
    try:
        # Provide the session to the caller
        yield db
    finally:
        # Close the session after use
        db.close()