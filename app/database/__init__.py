"""
DATABASE (Engine & Session Management)
======================================
This directory manages database connectivity:
1. `base.py`       -> SQLAlchemy DeclarativeBase for ORM models
2. `connection.py` -> SQLAlchemy Engine and sessionmaker generator (`get_db`)
"""

from app.database.base import Base
from app.database.connection import engine, SessionLocal, get_db

__all__ = ["Base", "engine", "SessionLocal", "get_db"]
