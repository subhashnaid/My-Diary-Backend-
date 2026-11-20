import uuid
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.diary import (
    DiaryEntryCreate,
    DiaryEntryUpdate,
    DiaryEntryResponse,
    DiaryEntryCreatedResponse
)
from app.schemas.auth import MessageResponse
from app.services.diary_service import DiaryService

router = APIRouter(prefix="/api/diary", tags=["Diary Entries"])


@router.get(
    "",
    response_model=List[DiaryEntryResponse],
    summary="Retrieve all diary entries for the current user"
)
def get_entries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return DiaryService.get_entries(db, current_user.id)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=DiaryEntryCreatedResponse,
    summary="Create a new diary entry"
)
def create_entry(
    request: DiaryEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return DiaryService.create_entry(db, current_user.id, request)


@router.get(
    "/{entry_id}",
    response_model=DiaryEntryResponse,
    summary="Retrieve a specific diary entry by ID"
)
def get_entry(
    entry_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return DiaryService.get_entry_by_id(db, current_user.id, entry_id)


@router.put(
    "/{entry_id}",
    summary="Update an existing diary entry"
)
def update_entry(
    entry_id: uuid.UUID,
    request: DiaryEntryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    updated = DiaryService.update_entry(db, current_user.id, entry_id, request)
    return {
        "message": "Entry updated",
        "entry": DiaryEntryResponse.model_validate(updated).model_dump(mode="json")
    }


@router.delete(
    "/{entry_id}",
    response_model=MessageResponse,
    summary="Delete a diary entry"
)
def delete_entry(
    entry_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    DiaryService.delete_entry(db, current_user.id, entry_id)
    return MessageResponse(message="Entry deleted")
