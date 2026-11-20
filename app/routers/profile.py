import uuid
from typing import Dict, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import (
    UserProfile,
    ProfileUpdate,
    PasswordChange,
    AccountDelete,
    ProfileStatistics,
    UserPreferencesUpdate,
    UserPreferencesRead,
)
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/api/profile", tags=["Profile & Settings"])


@router.get("", response_model=UserProfile, summary="Retrieve authenticated user profile")
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns user details: id, username, email, avatar_url, created_at, and preferences.
    """
    data = ProfileService.get_profile_data(db, current_user)
    return data


@router.put("", response_model=UserProfile, summary="Update profile information")
def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Updates username, email, or linked preferences.
    """
    updated = ProfileService.update_profile(
        db,
        current_user,
        username=payload.username,
        email=payload.email,
        theme=payload.theme,
        notifications_enabled=payload.notifications_enabled,
        reminder_time_str=payload.reminder_time
    )
    return updated


@router.post("/avatar", summary="Upload or update user profile picture")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Uploads avatar image to Supabase Storage and updates the user's avatar_url.
    Validates MIME type (JPEG, PNG, WebP) and size (< 5MB).
    """
    avatar_url = await ProfileService.upload_avatar(db, current_user, file)
    return {
        "message": "Avatar uploaded successfully",
        "avatar_url": avatar_url
    }


@router.delete("/avatar", summary="Remove profile picture")
def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Removes user profile picture and resets avatar_url to null.
    """
    ProfileService.remove_avatar(db, current_user)
    return {"message": "Avatar removed successfully"}


@router.put("/password", summary="Change account password")
def change_password(
    payload: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Verifies the existing password before setting the new password.
    """
    ProfileService.change_password(
        db,
        current_user,
        current_password=payload.current_password,
        new_password=payload.new_password
    )
    return {"message": "Password updated successfully"}


@router.delete("/account", summary="Permanently delete user account")
def delete_account(
    payload: AccountDelete,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Permanently deletes user account and cascades deletion of all diary entries.
    Requires password re-authentication and 'DELETE' confirmation text.
    """
    ProfileService.delete_account(
        db,
        current_user,
        password=payload.password,
        confirmation=payload.confirmation
    )
    return {"message": "Account successfully deleted"}


@router.get("/statistics", response_model=ProfileStatistics, summary="Get personal diary statistics")
def get_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Computes real diary statistics:
    - Total entries count
    - Total words written
    - Current writing streak (in consecutive days)
    - Longest writing streak (in consecutive days)
    """
    stats = ProfileService.calculate_statistics(db, current_user.id)
    return stats


@router.put("/preferences", summary="Update user preferences")
def update_preferences(
    payload: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Dedicated endpoint to update theme, notifications enabled, and reminder time.
    """
    updated = ProfileService.update_profile(
        db,
        current_user,
        theme=payload.theme,
        notifications_enabled=payload.notifications_enabled,
        reminder_time_str=payload.reminder_time
    )
    return {
        "message": "Preferences updated successfully",
        "preferences": updated["preferences"]
    }


@router.get("/export", summary="Export all personal diary data")
def export_data(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exports all personal data as structured JSON for backup or download.
    """
    export_payload = ProfileService.export_user_data(db, current_user)
    return export_payload
