"""
REPOSITORIES (Data Access Layer)
================================
This directory contains direct database interaction logic using SQLAlchemy 2.0:
1. SQL queries, filtering, sorting, pagination
2. CRUD operations on database models
3. Isolation of persistence concerns from business logic

RULES:
- Repositories ONLY execute queries and return model objects or lists.
- Repositories do NOT contain business authorization rules.
"""

from app.repositories.user_repository import UserRepository
from app.repositories.diary_repository import DiaryRepository

__all__ = ["UserRepository", "DiaryRepository"]
