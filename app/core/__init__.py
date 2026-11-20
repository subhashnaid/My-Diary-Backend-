"""
CORE (Application Infrastructure & Security)
============================================
1. `config.py`       -> Environment settings
2. `security.py`     -> Argon2 hashing & JWT utilities
3. `dependencies.py` -> Request dependencies (auth verification)
"""

from app.core.config import settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.core.supabase import supabase_client

__all__ = [
    "settings",
    "hash_password",
    "verify_password",
    "create_access_token",
    "decode_access_token",
    "supabase_client",
]
