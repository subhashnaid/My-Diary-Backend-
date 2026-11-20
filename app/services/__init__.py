"""
SERVICES (Business Logic Layer)
===============================
This directory contains the core business logic of the application:
1. Business validation & domain rules (e.g., verifying user ownership)
2. Password hashing & token generation orchestration
3. Orchestrating database repositories

RULES:
- Services NEVER touch HTTP requests or responses directly.
- Services raise HTTPException when business invariants are violated.
"""

from app.services.auth_service import AuthService
from app.services.diary_service import DiaryService

__all__ = ["AuthService", "DiaryService"]
