from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from app.schemas.user import UserProfile
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token


class AuthService:
    @staticmethod
    def register(db: Session, request: RegisterRequest) -> User:
        # Check duplicate email
        existing_email = UserRepository.get_by_email(db, request.email)
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists"
            )

        # Check duplicate username
        existing_username = UserRepository.get_by_username(db, request.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already taken"
            )

        # Hash password with Argon2
        hashed = hash_password(request.password)

        # Create user
        user = UserRepository.create(
            db=db,
            username=request.username,
            email=request.email,
            password_hash=hashed
        )
        return user

    @staticmethod
    def login(db: Session, request: LoginRequest) -> TokenResponse:
        user = UserRepository.get_by_email(db, request.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        if not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        token = create_access_token(user.id)
        user_profile = UserProfile(
            id=user.id,
            username=user.username,
            email=user.email,
            avatar_url=user.avatar_url,
            created_at=user.created_at
        )

        return TokenResponse(
            token=token,
            access_token=token,
            token_type="bearer",
            user=user_profile
        )
