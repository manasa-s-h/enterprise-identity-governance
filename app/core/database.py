import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Load environment variables from the project's .env file
load_dotenv()

# Use PostgreSQL when DATABASE_URL is configured.
# Otherwise, fall back to the existing SQLite database.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./identity_governance.db"
)

# SQLite needs a special connection argument.
connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()