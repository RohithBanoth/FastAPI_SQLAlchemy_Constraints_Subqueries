"""Configure the database connection and manage database sessions."""

import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv()
DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SESSION_LOCAL = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def get_db() -> Generator[Session, None, None]:
    """Provide a database session and close it after request processing."""
    db = SESSION_LOCAL()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()