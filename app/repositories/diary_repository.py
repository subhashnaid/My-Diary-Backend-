import uuid
from datetime import date
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from app.models.diary import DiaryEntry


class DiaryRepository:
    @staticmethod
    def get_by_id(db: Session, entry_id: uuid.UUID) -> Optional[DiaryEntry]:
        stmt = select(DiaryEntry).where(DiaryEntry.id == entry_id)
        return db.scalars(stmt).first()

    @staticmethod
    def get_by_user_id(db: Session, user_id: uuid.UUID) -> List[DiaryEntry]:
        stmt = (
            select(DiaryEntry)
            .where(DiaryEntry.user_id == user_id)
            .order_by(desc(DiaryEntry.entry_date), desc(DiaryEntry.created_at))
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def create(
        db: Session,
        user_id: uuid.UUID,
        title: str,
        content: str,
        entry_date: date
    ) -> DiaryEntry:
        entry = DiaryEntry(
            id=uuid.uuid4(),
            user_id=user_id,
            title=title.strip(),
            content=content,
            entry_date=entry_date
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry

    @staticmethod
    def update(
        db: Session,
        entry: DiaryEntry,
        title: Optional[str] = None,
        content: Optional[str] = None,
        entry_date: Optional[date] = None
    ) -> DiaryEntry:
        if title is not None:
            entry.title = title.strip()
        if content is not None:
            entry.content = content
        if entry_date is not None:
            entry.entry_date = entry_date

        db.commit()
        db.refresh(entry)
        return entry

    @staticmethod
    def delete(db: Session, entry: DiaryEntry) -> None:
        db.delete(entry)
        db.commit()
