"""
app/models/schemas.py — Pydantic request/response schemas
These are the data contracts between pipeline layers.
"""
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date, datetime
from enum import Enum


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


# ─────────────────────────────────────────────────────
# REQUEST SCHEMAS
# ─────────────────────────────────────────────────────

class TranscriptRequest(BaseModel):
    transcript: str
    meeting_title: Optional[str] = "Untitled Meeting"
    attendees: Optional[list[str]] = []
    meeting_date: Optional[str] = None  # ISO date string


# ─────────────────────────────────────────────────────
# INTERNAL PIPELINE SCHEMAS
# ─────────────────────────────────────────────────────

class ActionItem(BaseModel):
    id: Optional[str] = None
    title: str
    description: Optional[str] = ""
    assignee: Optional[str] = None
    deadline: Optional[str] = None   # ISO date string
    priority: Priority = Priority.MEDIUM
    labels: list[str] = []


class MeetingExtraction(BaseModel):
    meeting_title: str
    summary: str
    decisions: list[str]
    action_items: list[ActionItem]


# ─────────────────────────────────────────────────────
# RESPONSE SCHEMAS
# ─────────────────────────────────────────────────────

class JiraTicketResult(BaseModel):
    action_item_id: str
    action_item_title: str
    jira_key: Optional[str] = None
    url: Optional[str] = None
    status: str  # "created" | "failed" | "skipped"
    error: Optional[str] = None


class SlackResult(BaseModel):
    status: str
    channel: Optional[str] = None
    sent_at: Optional[str] = None
    error: Optional[str] = None


class PipelineResponse(BaseModel):
    meeting_id: str
    processed_at: str
    meeting_title: str
    summary: str
    decisions: list[str]
    action_items: list[ActionItem]
    jira_tickets: list[JiraTicketResult]
    slack_notification: SlackResult
    pipeline_status: str  # "success" | "partial" | "failed"
    errors: list[str]
