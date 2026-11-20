from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, MessageResponse
from app.schemas.user import UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=MessageResponse,
    summary="Register a new user account"
)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    AuthService.register(db, request)
    return MessageResponse(message="User registered successfully")


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=TokenResponse,
    summary="Authenticate user and obtain JWT token"
)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    return AuthService.login(db, request)


@router.get(
    "/me",
    status_code=status.HTTP_200_OK,
    response_model=UserRead,
    summary="Get current authenticated user profile"
)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
