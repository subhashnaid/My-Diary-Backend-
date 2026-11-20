"""
ROUTERS (API Transport Layer / Controllers)
===========================================
This directory contains HTTP route definitions:
1. HTTP methods (GET, POST, PUT, DELETE)
2. URL paths and query/path parameter declarations
3. HTTP Status codes & Swagger tags
4. Calling Services and returning response models
"""

from fastapi import APIRouter
from app.routers.auth import router as auth_router
from app.routers.diary import router as diary_router
from app.routers.profile import router as profile_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(diary_router)
api_router.include_router(profile_router)

__all__ = ["api_router", "auth_router", "diary_router", "profile_router"]
