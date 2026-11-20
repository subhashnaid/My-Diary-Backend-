import os
import re
import uuid
from datetime import date, datetime, timedelta, time
from typing import Dict, List, Optional, Tuple
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.diary import DiaryEntry
from app.models.user_preferences import UserPreferences
from app.repositories.user_repository import UserRepository
from app.repositories.diary_repository import DiaryRepository
from app.core.security import verify_password, get_password_hash
from app.core.supabase import supabase_client
from app.core.config import settings


class ProfileService:
    ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

    @staticmethod
    def get_profile_data(db: Session, user: User) -> Dict:
        pref = UserRepository.get_or_create_preferences(db, user.id)
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "avatar_url": user.avatar_url,
            "created_at": user.created_at,
            "updated_at": user.updated_at,
            "preferences": {
                "id": pref.id,
                "theme": pref.theme,
                "notifications_enabled": pref.notifications_enabled,
                "reminder_time": pref.reminder_time.strftime("%H:%M:%S") if pref.reminder_time else None,
                "updated_at": pref.updated_at,
            }
        }

    @staticmethod
    def update_profile(
        db: Session,
        user: User,
        username: Optional[str] = None,
        email: Optional[str] = None,
        theme: Optional[str] = None,
        notifications_enabled: Optional[bool] = None,
        reminder_time_str: Optional[str] = None
    ) -> Dict:
        # 1. Update username if provided and changed
        if username and username.strip() != user.username:
            existing = UserRepository.get_by_username(db, username.strip())
            if existing and existing.id != user.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username is already taken"
                )
            user.username = username.strip()

        # 2. Update email if provided and changed
        if email and email.lower().strip() != user.email:
            existing = UserRepository.get_by_email(db, email.lower().strip())
            if existing and existing.id != user.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email is already in use by another account"
                )
            user.email = email.lower().strip()

        UserRepository.update_profile(db, user)

        # 3. Update preferences if provided
        parsed_time = None
        if reminder_time_str:
            try:
                # Accept HH:MM or HH:MM:SS
                parts = [int(p) for p in reminder_time_str.split(":")]
                if len(parts) == 2:
                    parsed_time = time(parts[0], parts[1])
                elif len(parts) == 3:
                    parsed_time = time(parts[0], parts[1], parts[2])
            except Exception:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid reminder_time format. Use HH:MM or HH:MM:SS"
                )

        UserRepository.update_preferences(
            db,
            user.id,
            theme=theme,
            notifications_enabled=notifications_enabled,
            reminder_time=parsed_time
        )

        return ProfileService.get_profile_data(db, user)

    @staticmethod
    async def upload_avatar(db: Session, user: User, file: UploadFile) -> str:
        # Validate MIME type
        content_type = file.content_type
        if content_type not in ProfileService.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type '{content_type}'. Allowed types: JPEG, PNG, WebP, GIF."
            )

        # Read and validate size
        file_bytes = await file.read()
        if len(file_bytes) > ProfileService.MAX_IMAGE_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds the 5MB maximum limit."
            )

        file_ext = os.path.splitext(file.filename or "")[1].lower()
        if not file_ext:
            file_ext = ".jpg" if "jpeg" in content_type else ".png"

        unique_filename = f"avatar_{user.id}_{int(datetime.now().timestamp())}{file_ext}"
        storage_path = f"users/{user.id}/{unique_filename}"
        public_url = None

        # 1. Attempt upload to Supabase Storage bucket 'avatars'
        if supabase_client:
            try:
                # Try uploading to 'avatars' bucket
                res = supabase_client.storage.from_("avatars").upload(
                    path=storage_path,
                    file=file_bytes,
                    file_options={"content-type": content_type, "upsert": "true"}
                )
                public_url = supabase_client.storage.from_("avatars").get_public_url(storage_path)
            except Exception as e:
                print(f"[!] Supabase Storage notice (will use local static fallback): {e}")

        # 2. Local fallback if Supabase bucket is unconfigured
        if not public_url:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            upload_dir = os.path.join(base_dir, "public", "uploads", "avatars")
            os.makedirs(upload_dir, exist_ok=True)
            local_file_path = os.path.join(upload_dir, unique_filename)
            with open(local_file_path, "wb") as f:
                f.write(file_bytes)
            public_url = f"/uploads/avatars/{unique_filename}"

        UserRepository.update_avatar(db, user, public_url)
        return public_url

    @staticmethod
    def remove_avatar(db: Session, user: User) -> None:
        UserRepository.update_avatar(db, user, None)

    @staticmethod
    def change_password(
        db: Session,
        user: User,
        current_password: str,
        new_password: str
    ) -> None:
        if not verify_password(current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )

        if len(new_password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be at least 6 characters"
            )

        new_hash = get_password_hash(new_password)
        UserRepository.update_password(db, user, new_hash)

    @staticmethod
    def delete_account(
        db: Session,
        user: User,
        password: str,
        confirmation: str
    ) -> None:
        if confirmation.strip().upper() != "DELETE":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Confirmation string must be 'DELETE'"
            )

        if not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect password. Account deletion aborted."
            )

        UserRepository.delete(db, user)

    @staticmethod
    def calculate_statistics(db: Session, user_id: uuid.UUID) -> Dict:
        """
        Calculates user statistics from real database records:
        - Total entries count
        - Total words written
        - Current writing streak (in consecutive days)
        - Longest writing streak (in consecutive days)
        """
        entries = DiaryRepository.get_by_user_id(db, user_id)

        if not entries:
            return {
                "total_entries": 0,
                "total_words": 0,
                "current_streak": 0,
                "longest_streak": 0,
            }

        total_entries = len(entries)

        # Word count calculation
        total_words = 0
        for entry in entries:
            # Clean content and count space-separated words
            words = re.findall(r'\b\w+\b', entry.content)
            total_words += len(words)

        # Streak calculation based on distinct entry dates
        distinct_dates = sorted(list({entry.entry_date for entry in entries}), reverse=True)

        if not distinct_dates:
            return {
                "total_entries": total_entries,
                "total_words": total_words,
                "current_streak": 0,
                "longest_streak": 0,
            }

        today = date.today()
        yesterday = today - timedelta(days=1)

        # 1. Current streak calculation
        # If user wrote today or yesterday, streak is currently active
        current_streak = 0
        if distinct_dates[0] == today:
            current_streak = 1
            expected_date = today - timedelta(days=1)
            for d in distinct_dates[1:]:
                if d == expected_date:
                    current_streak += 1
                    expected_date -= timedelta(days=1)
                else:
                    break
        elif distinct_dates[0] == yesterday:
            # User hasn't written today yet, but wrote yesterday -> streak active!
            current_streak = 1
            expected_date = yesterday - timedelta(days=1)
            for d in distinct_dates[1:]:
                if d == expected_date:
                    current_streak += 1
                    expected_date -= timedelta(days=1)
                else:
                    break
        else:
            # Last entry was before yesterday -> streak broken
            current_streak = 0

        # 2. Longest streak calculation across all historical dates
        sorted_asc = sorted(distinct_dates)
        longest_streak = 1
        temp_streak = 1

        for i in range(1, len(sorted_asc)):
            diff = (sorted_asc[i] - sorted_asc[i - 1]).days
            if diff == 1:
                temp_streak += 1
                if temp_streak > longest_streak:
                    longest_streak = temp_streak
            elif diff > 1:
                temp_streak = 1

        return {
            "total_entries": total_entries,
            "total_words": total_words,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
        }

    @staticmethod
    def export_user_data(db: Session, user: User) -> Dict:
        """Exports all user profile and diary records as portable JSON data."""
        entries = DiaryRepository.get_by_user_id(db, user.id)
        stats = ProfileService.calculate_statistics(db, user.id)
        pref = UserRepository.get_or_create_preferences(db, user.id)

        return {
            "user": {
                "id": str(user.id),
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
            },
            "preferences": {
                "theme": pref.theme,
                "notifications_enabled": pref.notifications_enabled,
                "reminder_time": pref.reminder_time.strftime("%H:%M:%S") if pref.reminder_time else None,
            },
            "statistics": stats,
            "diary_entries": [
                {
                    "id": str(e.id),
                    "title": e.title,
                    "content": e.content,
                    "entry_date": e.entry_date.isoformat(),
                    "created_at": e.created_at.isoformat(),
                }
                for e in entries
            ],
            "exported_at": datetime.now().isoformat(),
        }
