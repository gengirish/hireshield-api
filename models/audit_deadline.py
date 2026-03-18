from sqlalchemy import Column, Integer, String, Text, Date, DateTime
from sqlalchemy.sql import func
from database import Base


class AuditDeadline(Base):
    __tablename__ = "audit_deadlines"
    __table_args__ = {"schema": "hireshield"}

    id = Column(Integer, primary_key=True, index=True)
    jurisdiction = Column(String(100), nullable=False)  # "NYC LL144", "CO AI Act", "IL HB 3773"
    deadline_date = Column(Date, nullable=False)
    description = Column(Text)
    status = Column(String(20), default="upcoming")  # upcoming/in_progress/completed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
