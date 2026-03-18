from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from database import get_db
from models.aedt_tool import AEDTTool

router = APIRouter(prefix="/api/tools", tags=["tools"])


class AEDTToolCreate(BaseModel):
    name: str
    vendor: str
    decision_point: str
    states_used: List[str] = []
    candidate_volume_annual: int = 0
    is_active: bool = True


class AEDTToolResponse(BaseModel):
    id: int
    name: str
    vendor: str
    decision_point: str
    states_used: List[str]
    candidate_volume_annual: int
    is_active: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


@router.get("", response_model=List[AEDTToolResponse])
async def get_tools(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AEDTTool).order_by(AEDTTool.created_at.desc()))
    return result.scalars().all()


@router.post("", response_model=AEDTToolResponse)
async def create_tool(tool: AEDTToolCreate, db: AsyncSession = Depends(get_db)):
    db_tool = AEDTTool(**tool.model_dump())
    db.add(db_tool)
    await db.commit()
    await db.refresh(db_tool)
    return db_tool
