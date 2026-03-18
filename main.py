import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from database import engine, Base
from models import AEDTTool, NoticeLog, AuditDeadline
from routers import tools, notices, deadlines, ai

app = FastAPI(
    title="HireShield API",
    description="AI Recruiting Compliance Copilot — MVP #16 BuildwithAiGiri",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://hireshield.intelliforge.digital",
        "https://hireshield-frontend.vercel.app",
        "http://localhost:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tools.router)
app.include_router(notices.router)
app.include_router(deadlines.router)
app.include_router(ai.router)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        # Create schema
        await conn.execute(text("CREATE SCHEMA IF NOT EXISTS hireshield"))
        # Create tables
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "HireShield API",
        "version": "1.0.0",
        "mvp": "#16 BuildwithAiGiri"
    }


@app.get("/")
async def root():
    return {
        "message": "HireShield API — AI Recruiting Compliance Copilot",
        "docs": "/docs",
        "health": "/health"
    }
