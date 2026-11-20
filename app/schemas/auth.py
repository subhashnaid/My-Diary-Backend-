from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.schemas.user import UserProfile


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None


class TokenResponse(BaseModel):
    token: str
    access_token: str
    token_type: str = "bearer"
    user: UserProfile
