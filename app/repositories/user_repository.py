import uuid
from datetime import datetime, timezone, time
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.user_preferences import UserPreferences


class UserRepository:
    @staticmethod
    def get_by_id(db: Session, user_id: uuid.UUID) -> Optional[User]:
        stmt = select(User).where(User.id == user_id)
        return db.scalars(stmt).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email.lower().strip())
        return db.scalars(stmt).first()

    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        stmt = select(User).where(User.username == username.strip())
        return db.scalars(stmt).first()

    @staticmethod
    def create(db: Session, username: str, email: str, password_hash: str) -> User:
        user = User(
            id=uuid.uuid4(),
            username=username.strip(),
            email=email.lower().strip(),
            password_hash=password_hash
        )
        db.add(user)
        db.flush()

        # Create default preferences
        pref = UserPreferences(
            id=uuid.uuid4(),
            user_id=user.id,
            theme="system",
            notifications_enabled=True,
            reminder_time=None
        )
        db.add(pref)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def update_profile(
        db: Session,
        user: User,
        username: Optional[str] = None,
        email: Optional[str] = None
    ) -> User:
        if username:
            user.username = username.strip()
        if email:
            user.email = email.lower().strip()
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def update_avatar(db: Session, user: User, avatar_url: Optional[str]) -> User:
        user.avatar_url = avatar_url
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def update_password(db: Session, user: User, password_hash: str) -> User:
        user.password_hash = password_hash
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def delete(db: Session, user: User) -> None:
        db.delete(user)
        db.commit()

    @staticmethod
    def get_or_create_preferences(db: Session, user_id: uuid.UUID) -> UserPreferences:
        stmt = select(UserPreferences).where(UserPreferences.user_id == user_id)
        pref = db.scalars(stmt).first()
        if not pref:
            pref = UserPreferences(
                id=uuid.uuid4(),
                user_id=user_id,
                theme="system",
                notifications_enabled=True,
                reminder_time=None
            )
            db.add(pref)
            db.commit()
            db.refresh(pref)
        return pref

    @staticmethod
    def update_preferences(
        db: Session,
        user_id: uuid.UUID,
        theme: Optional[str] = None,
        notifications_enabled: Optional[bool] = None,
        reminder_time: Optional[time] = None
    ) -> UserPreferences:
        pref = UserRepository.get_or_create_preferences(db, user_id)
        if theme is not None:
            pref.theme = theme.lower().strip()
        if notifications_enabled is not None:
            pref.notifications_enabled = notifications_enabled
        if reminder_time is not None:
            pref.reminder_time = reminder_time
        pref.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(pref)
        return pref
