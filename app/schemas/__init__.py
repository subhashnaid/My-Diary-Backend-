"""
SCHEMAS (Data Transfer Objects & Validation)
===========================================
This directory contains Pydantic models used for:
1. Request validation (incoming HTTP payloads)
2. Response serialization (outgoing JSON structure)
3. Data contracts between client (Mobile / Web) and backend
"""

from app.schemas.user import UserBase, UserCreate, UserRead, UserProfile
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, MessageResponse
from app.schemas.diary import (
    DiaryEntryBase,
    DiaryEntryCreate,
    DiaryEntryUpdate,
    DiaryEntryResponse,
    DiaryEntryCreatedResponse,
)

__all__ = [
    # User Schemas
    "UserBase",
    "UserCreate",
    "UserRead",
    "UserProfile",
    # Auth Schemas
    "RegisterRequest",
    "LoginRequest",
    "TokenResponse",
    "MessageResponse",
    # Diary Schemas
    "DiaryEntryBase",
    "DiaryEntryCreate",
    "DiaryEntryUpdate",
    "DiaryEntryResponse",
    "DiaryEntryCreatedResponse",
]
