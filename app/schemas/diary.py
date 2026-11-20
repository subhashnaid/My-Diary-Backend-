import uuid
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class DiaryEntryBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Title of the entry")
    content: str = Field(..., min_length=1, description="Content of the diary entry")
    entry_date: date = Field(..., description="Date of the entry (YYYY-MM-DD)")


class DiaryEntryCreate(DiaryEntryBase):
    pass


class DiaryEntryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    entry_date: Optional[date] = None


class DiaryEntryResponse(DiaryEntryBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DiaryEntryCreatedResponse(BaseModel):
    message: str = "Entry created"
    entryId: uuid.UUID
    id: uuid.UUID
    title: str
    content: str
    entry_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
