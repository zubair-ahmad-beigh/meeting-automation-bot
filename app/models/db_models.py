"""
app/models/db_models.py — SQLAlchemy ORM models for audit/persistence.
Uses async SQLite for simplicity (swap PostgreSQL in production).
"""
from sqlalchemy import Column, String, Text, DateTime, JSON, Integer
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime, timezone


class Base(AsyncAttrs, DeclarativeBase):
    pass


class MeetingRecord(Base):
    __tablename__ = "meetings"

    id            = Column(String, primary_key=True)           # UUID
    title         = Column(String, nullable=False)
    transcript    = Column(Text, nullable=False)
    transcript_hash = Column(String, unique=True, index=True)  # SHA-256 for dedup
    summary       = Column(Text)
    decisions     = Column(JSON)                               # list[str]
    action_items  = Column(JSON)                               # list[dict]
    jira_tickets  = Column(JSON)                               # list[dict]
    slack_status  = Column(String)
    pipeline_status = Column(String)
    errors        = Column(JSON)
    created_at    = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at    = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))
