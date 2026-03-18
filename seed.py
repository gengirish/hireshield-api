import asyncio
import os
from datetime import datetime, date
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text, select

DATABASE_URL = os.getenv("DATABASE_URL", "")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+asyncpg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def seed():
    from models.aedt_tool import AEDTTool
    from models.notice_log import NoticeLog
    from models.audit_deadline import AuditDeadline

    async with AsyncSessionLocal() as session:
        # Check if already seeded
        result = await session.execute(select(AEDTTool))
        existing = result.scalars().first()
        if existing:
            print("Already seeded, skipping...")
            return

        # Seed AEDT tools
        tools = [
            AEDTTool(
                name="HireVue",
                vendor="HireVue Inc.",
                decision_point="interview",
                states_used=["NY", "CO", "CA", "TX"],
                candidate_volume_annual=15000,
                is_active=True
            ),
            AEDTTool(
                name="Pymetrics",
                vendor="Pymetrics Inc.",
                decision_point="resume_screen",
                states_used=["NY", "CO"],
                candidate_volume_annual=8500,
                is_active=True
            ),
            AEDTTool(
                name="Paradox/Olivia",
                vendor="Paradox AI",
                decision_point="resume_screen",
                states_used=["NY", "IL"],
                candidate_volume_annual=12000,
                is_active=True
            ),
        ]
        session.add_all(tools)
        await session.flush()

        # Seed audit deadlines
        deadlines = [
            AuditDeadline(
                jurisdiction="NYC LL144",
                deadline_date=date(2026, 12, 31),
                description="Annual bias audit required for all AEDT used in NYC hiring. Must be conducted by independent auditor and results published.",
                status="upcoming"
            ),
            AuditDeadline(
                jurisdiction="CO AI Act",
                deadline_date=date(2026, 6, 1),
                description="Colorado Artificial Intelligence Act enforcement begins. Requires candidate notification within 10 days of adverse AI-assisted decision.",
                status="upcoming"
            ),
            AuditDeadline(
                jurisdiction="CA ADMT",
                deadline_date=date(2026, 9, 1),
                description="California Automated Decision-Making Technology rules require pre-use notice and opt-out mechanism for automated hiring decisions.",
                status="upcoming"
            ),
        ]
        session.add_all(deadlines)
        await session.flush()

        # Seed notice logs
        now = datetime.utcnow()
        notices = [
            NoticeLog(
                candidate_name="Sarah Johnson",
                candidate_email="sarah.johnson@email.com",
                aedt_tool_id=tools[0].id,
                notice_sent_at=now,
                notice_type="nyc_ll144",
                delivery_status="delivered"
            ),
            NoticeLog(
                candidate_name="Marcus Williams",
                candidate_email="marcus.w@example.com",
                aedt_tool_id=tools[1].id,
                notice_sent_at=now,
                notice_type="co_ai_act",
                delivery_status="sent"
            ),
            NoticeLog(
                candidate_name="Priya Sharma",
                candidate_email="priya.sharma@gmail.com",
                aedt_tool_id=tools[2].id,
                notice_sent_at=now,
                notice_type="nyc_ll144",
                delivery_status="delivered"
            ),
            NoticeLog(
                candidate_name="David Chen",
                candidate_email="d.chen@outlook.com",
                aedt_tool_id=tools[0].id,
                notice_sent_at=now,
                notice_type="ca_admt",
                delivery_status="sent"
            ),
            NoticeLog(
                candidate_name="Angela Torres",
                candidate_email="angela.torres@company.com",
                aedt_tool_id=tools[1].id,
                notice_sent_at=now,
                notice_type="co_ai_act",
                delivery_status="failed"
            ),
        ]
        session.add_all(notices)
        await session.commit()
        print("Seeding complete!")


if __name__ == "__main__":
    asyncio.run(seed())
