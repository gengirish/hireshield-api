from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from database import Base


class AEDTTool(Base):
    __tablename__ = "aedt_tools"
    __table_args__ = {"schema": "hireshield"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    vendor = Column(String(200), nullable=False)
    decision_point = Column(String(100), nullable=False)  # "resume_screen", "interview", "offer"
    states_used = Column(JSON, default=[])
    candidate_volume_annual = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
