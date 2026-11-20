import uuid
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.diary_repository import DiaryRepository
from app.schemas.diary import (
    DiaryEntryCreate,
    DiaryEntryUpdate,
    DiaryEntryResponse,
    DiaryEntryCreatedResponse
)
from app.models.diary import DiaryEntry


class DiaryService:
    @staticmethod
    def create_entry(
        db: Session,
        user_id: uuid.UUID,
        request: DiaryEntryCreate
    ) -> DiaryEntryCreatedResponse:
        entry = DiaryRepository.create(
            db=db,
            user_id=user_id,
            title=request.title,
            content=request.content,
            entry_date=request.entry_date
        )
        return DiaryEntryCreatedResponse(
            message="Entry created",
            entryId=entry.id,
            id=entry.id,
            title=entry.title,
            content=entry.content,
            entry_date=entry.entry_date,
            created_at=entry.created_at
        )

    @staticmethod
    def get_entries(db: Session, user_id: uuid.UUID) -> List[DiaryEntryResponse]:
        entries = DiaryRepository.get_by_user_id(db, user_id)
        return [DiaryEntryResponse.model_validate(e) for e in entries]

    @staticmethod
    def get_entry_by_id(
        db: Session,
        user_id: uuid.UUID,
        entry_id: uuid.UUID
    ) -> DiaryEntryResponse:
        entry = DiaryRepository.get_by_id(db, entry_id)
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entry not found"
            )
        if entry.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized"
            )
        return DiaryEntryResponse.model_validate(entry)

    @staticmethod
    def update_entry(
        db: Session,
        user_id: uuid.UUID,
        entry_id: uuid.UUID,
        request: DiaryEntryUpdate
    ) -> DiaryEntryResponse:
        entry = DiaryRepository.get_by_id(db, entry_id)
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entry not found"
            )
        if entry.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized"
            )

        updated = DiaryRepository.update(
            db=db,
            entry=entry,
            title=request.title,
            content=request.content,
            entry_date=request.entry_date
        )
        return DiaryEntryResponse.model_validate(updated)

    @staticmethod
    def delete_entry(
        db: Session,
        user_id: uuid.UUID,
        entry_id: uuid.UUID
    ) -> None:
        entry = DiaryRepository.get_by_id(db, entry_id)
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Entry not found"
            )
        if entry.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized"
            )

        DiaryRepository.delete(db, entry)
