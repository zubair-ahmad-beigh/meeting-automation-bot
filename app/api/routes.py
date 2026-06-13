"""
app/api/routes.py — FastAPI route definitions
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import TranscriptRequest, PipelineResponse
from app.services.pipeline_service import run_pipeline
from app.database import get_db
from app.config import get_settings
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


# ─────────────────────────────────────────────────────
# API KEY GUARD
# ─────────────────────────────────────────────────────
from fastapi.security import APIKeyHeader
from fastapi import Security

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def verify_api_key(api_key: str | None = Security(api_key_header)):
    settings = get_settings()
    # In dev mode, skip auth if key matches default
    if api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing API key. Set X-API-Key header.",
        )
    return api_key


# ─────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────

@router.get("/health", tags=["Health"])
async def health_check():
    """Simple liveness probe."""
    return {"status": "ok", "service": "meeting-automation"}


@router.post(
    "/process",
    response_model=PipelineResponse,
    status_code=status.HTTP_200_OK,
    tags=["Pipeline"],
    summary="Process a meeting transcript end-to-end",
)
async def process_transcript(
    req: TranscriptRequest,
    db: AsyncSession = Depends(get_db),
    _api_key: str = Depends(verify_api_key),
):
    """
    **Full Pipeline**:
    1. Validate input transcript
    2. Extract action items, decisions, summary via LLM (GPT-4o)
    3. Create Jira tickets for each action item
    4. Post summary + ticket links to Slack
    5. Return structured JSON response

    Requires `X-API-Key` header (set `API_KEY` in `.env`).
    """
    settings = get_settings()

    # ── Input validation ──────────────────────────────────────────
    if len(req.transcript.strip()) < settings.min_transcript_length:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Transcript too short. Minimum {settings.min_transcript_length} characters required.",
        )

    if len(req.transcript) > settings.max_transcript_length:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Transcript too long. Maximum {settings.max_transcript_length} characters allowed.",
        )

    logger.info(
        "Processing transcript: title='%s', length=%d chars",
        req.meeting_title, len(req.transcript)
    )

    result = await run_pipeline(req, db)
    return result


@router.get(
    "/meetings",
    tags=["History"],
    summary="List processed meetings",
)
async def list_meetings(
    db: AsyncSession = Depends(get_db),
    _api_key: str = Depends(verify_api_key),
):
    """Returns the last 20 processed meetings from the DB."""
    from sqlalchemy import select, desc
    from app.models.db_models import MeetingRecord

    stmt = select(MeetingRecord).order_by(desc(MeetingRecord.created_at)).limit(20)
    result = await db.execute(stmt)
    records = result.scalars().all()

    return [
        {
            "meeting_id":       r.id,
            "title":            r.title,
            "pipeline_status":  r.pipeline_status,
            "slack_status":     r.slack_status,
            "action_items":     len(r.action_items or []),
            "jira_tickets":     len([t for t in (r.jira_tickets or []) if t.get("status") == "created"]),
            "created_at":       r.created_at.isoformat() if r.created_at else None,
        }
        for r in records
    ]
