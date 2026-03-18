from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
from datetime import date, datetime

from database import get_db
from models.audit_deadline import AuditDeadline

router = APIRouter(prefix="/api/deadlines", tags=["deadlines"])


class AuditDeadlineCreate(BaseModel):
    jurisdiction: str
    deadline_date: date
    description: Optional[str] = None
    status: str = "upcoming"


class AuditDeadlineUpdate(BaseModel):
    status: str


class AuditDeadlineResponse(BaseModel):
    id: int
    jurisdiction: str
    deadline_date: date
    description: Optional[str]
    status: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


@router.get("", response_model=List[AuditDeadlineResponse])
async def get_deadlines(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AuditDeadline).order_by(AuditDeadline.deadline_date))
    return result.scalars().all()


@router.post("", response_model=AuditDeadlineResponse)
async def create_deadline(deadline: AuditDeadlineCreate, db: AsyncSession = Depends(get_db)):
    db_deadline = AuditDeadline(**deadline.model_dump())
    db.add(db_deadline)
    await db.commit()
    await db.refresh(db_deadline)
    return db_deadline


@router.patch("/{deadline_id}", response_model=AuditDeadlineResponse)
async def update_deadline_status(
    deadline_id: int,
    update: AuditDeadlineUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(AuditDeadline).where(AuditDeadline.id == deadline_id))
    deadline = result.scalar_one_or_none()
    if not deadline:
        raise HTTPException(status_code=404, detail="Deadline not found")
    deadline.status = update.status
    await db.commit()
    await db.refresh(deadline)
    return deadline
