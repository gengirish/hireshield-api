from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from database import get_db
from models.notice_log import NoticeLog

router = APIRouter(prefix="/api/notices", tags=["notices"])


class NoticeLogCreate(BaseModel):
    candidate_name: str
    candidate_email: str
    aedt_tool_id: Optional[int] = None
    notice_sent_at: Optional[datetime] = None
    notice_type: str
    delivery_status: str = "sent"


class NoticeLogResponse(BaseModel):
    id: int
    candidate_name: str
    candidate_email: str
    aedt_tool_id: Optional[int]
    notice_sent_at: Optional[datetime]
    notice_type: str
    delivery_status: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class NoticeStats(BaseModel):
    total: int
    by_jurisdiction: dict
    by_status: dict


@router.get("", response_model=List[NoticeLogResponse])
async def get_notices(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(NoticeLog).order_by(NoticeLog.created_at.desc()))
    return result.scalars().all()


@router.post("", response_model=NoticeLogResponse)
async def create_notice(notice: NoticeLogCreate, db: AsyncSession = Depends(get_db)):
    if not notice.notice_sent_at:
        notice.notice_sent_at = datetime.utcnow()
    db_notice = NoticeLog(**notice.model_dump())
    db.add(db_notice)
    await db.commit()
    await db.refresh(db_notice)
    return db_notice


@router.get("/stats", response_model=NoticeStats)
async def get_notice_stats(db: AsyncSession = Depends(get_db)):
    # Total
    total_result = await db.execute(select(func.count(NoticeLog.id)))
    total = total_result.scalar() or 0

    # By jurisdiction
    juris_result = await db.execute(
        select(NoticeLog.notice_type, func.count(NoticeLog.id)).group_by(NoticeLog.notice_type)
    )
    by_jurisdiction = {row[0]: row[1] for row in juris_result.all()}

    # By status
    status_result = await db.execute(
        select(NoticeLog.delivery_status, func.count(NoticeLog.id)).group_by(NoticeLog.delivery_status)
    )
    by_status = {row[0]: row[1] for row in status_result.all()}

    return NoticeStats(total=total, by_jurisdiction=by_jurisdiction, by_status=by_status)
