import uuid
from datetime import datetime, time
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserPreferencesBase(BaseModel):
    theme: str = Field("system", description="Theme mode: light, dark, or system")
    notifications_enabled: bool = Field(True, description="Whether notifications are enabled")
    reminder_time: Optional[time] = Field(None, description="Daily reminder time (HH:MM:SS)")


class UserPreferencesUpdate(BaseModel):
    theme: Optional[str] = Field(None, description="Theme mode: light, dark, or system")
    notifications_enabled: Optional[bool] = Field(None, description="Whether notifications are enabled")
    reminder_time: Optional[str] = Field(None, description="Daily reminder time (HH:MM or HH:MM:SS)")


class UserPreferencesRead(BaseModel):
    id: uuid.UUID
    theme: str
    notifications_enabled: bool
    reminder_time: Optional[str] = None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: EmailStr = Field(..., description="Unique email address")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=128, description="Plaintext password")


class UserRead(UserBase):
    id: uuid.UUID
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class UserProfile(BaseModel):
    id: uuid.UUID
    username: str
    email: str
    avatar_url: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    preferences: Optional[UserPreferencesRead] = None

    model_config = ConfigDict(from_attributes=True)


class ProfileUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    theme: Optional[str] = None
    notifications_enabled: Optional[bool] = None
    reminder_time: Optional[str] = None


class PasswordChange(BaseModel):
    current_password: str = Field(..., min_length=1, description="Current account password")
    new_password: str = Field(..., min_length=6, max_length=128, description="New account password")


class AccountDelete(BaseModel):
    password: str = Field(..., min_length=1, description="Current account password for verification")
    confirmation: str = Field(..., description="Must explicitly confirm account deletion, e.g. 'DELETE'")


class ProfileStatistics(BaseModel):
    total_entries: int = Field(0, description="Total diary entries recorded")
    total_words: int = Field(0, description="Total words written across all entries")
    current_streak: int = Field(0, description="Current consecutive day writing streak")
    longest_streak: int = Field(0, description="Longest historical writing streak in days")
