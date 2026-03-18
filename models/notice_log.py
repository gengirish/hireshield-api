from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from database import Base


class NoticeLog(Base):
    __tablename__ = "notice_logs"
    __table_args__ = {"schema": "hireshield"}

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String(200), nullable=False)
    candidate_email = Column(String(200), nullable=False)
    aedt_tool_id = Column(Integer, ForeignKey("hireshield.aedt_tools.id"))
    notice_sent_at = Column(DateTime(timezone=True))
    notice_type = Column(String(50), nullable=False)  # "nyc_ll144", "co_ai_act", "ca_admt"
    delivery_status = Column(String(20), default="sent")  # sent/delivered/failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
