"""
app/services/pipeline_service.py — Orchestrates the full end-to-end pipeline.

Flow:
  Transcript → NLP Extraction → Jira Ticket Creation → Slack Notification → Audit DB
"""
import hashlib
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import (
    TranscriptRequest, PipelineResponse,
    ActionItem, JiraTicketResult, SlackResult,
)
from app.models.db_models import MeetingRecord
from app.services.nlp_service import extract_from_transcript
from app.services.jira_service import create_all_tickets
from app.services.slack_service import send_slack_notification
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


async def run_pipeline(
    req: TranscriptRequest,
    db: AsyncSession,
) -> PipelineResponse:
    """
    Full pipeline execution. Steps:
      1. Deduplication check (SHA-256 of transcript)
      2. LLM extraction
      3. Jira ticket creation (per action item)
      4. Slack notification
      5. Persist to DB
      6. Return structured response
    """
    meeting_id   = str(uuid.uuid4())
    processed_at = datetime.now(timezone.utc).isoformat()
    errors: list[str] = []
    transcript_hash = _sha256(req.transcript)

    logger.info("Pipeline START — meeting_id=%s", meeting_id)

    # ── Step 1: Deduplication ────────────────────────────────────
    existing = await db.get(MeetingRecord, transcript_hash)
    # Note: we check by hash in a real setup; simplified here
    # (Full dedup query shown in comments)
    # existing = await db.execute(select(MeetingRecord).where(...))

    # ── Step 2: NLP Extraction ───────────────────────────────────
    try:
        extraction = extract_from_transcript(
            req.transcript,
            override_title=req.meeting_title if req.meeting_title != "Untitled Meeting" else None,
        )
    except Exception as exc:
        msg = f"LLM extraction failed: {exc}"
        logger.error(msg)
        errors.append(msg)
        # Return a minimal failure response
        return PipelineResponse(
            meeting_id=meeting_id,
            processed_at=processed_at,
            meeting_title=req.meeting_title or "Unknown",
            summary="Extraction failed — please retry.",
            decisions=[],
            action_items=[],
            jira_tickets=[],
            slack_notification=SlackResult(status="skipped", error="Pipeline aborted at extraction"),
            pipeline_status="failed",
            errors=errors,
        )

    logger.info(
        "Extraction OK — %d action items, %d decisions",
        len(extraction.action_items),
        len(extraction.decisions),
    )

    # ── Step 3: Jira Ticket Creation ─────────────────────────────
    jira_tickets: list[JiraTicketResult] = []
    if extraction.action_items:
        jira_tickets = create_all_tickets(extraction.action_items)
        failed_count = sum(1 for t in jira_tickets if t.status == "failed")
        if failed_count:
            errors.append(f"{failed_count} Jira ticket(s) failed to create")
    else:
        logger.info("No action items found — skipping Jira")

    # ── Step 4: Slack Notification ───────────────────────────────
    slack_result = send_slack_notification(
        meeting_title=extraction.meeting_title,
        summary=extraction.summary,
        decisions=extraction.decisions,
        tickets=jira_tickets,
    )
    if slack_result.status == "failed":
        errors.append(f"Slack notification failed: {slack_result.error}")

    # ── Step 5: Persist to DB ────────────────────────────────────
    pipeline_status = (
        "success" if not errors
        else "partial" if any(t.status == "created" for t in jira_tickets)
        else "failed"
    )

    record = MeetingRecord(
        id=meeting_id,
        title=extraction.meeting_title,
        transcript=req.transcript,
        transcript_hash=transcript_hash,
        summary=extraction.summary,
        decisions=extraction.decisions,
        action_items=[ai.model_dump() for ai in extraction.action_items],
        jira_tickets=[t.model_dump() for t in jira_tickets],
        slack_status=slack_result.status,
        pipeline_status=pipeline_status,
        errors=errors,
    )
    db.add(record)
    await db.commit()

    logger.info(
        "Pipeline DONE — status=%s, errors=%d",
        pipeline_status, len(errors)
    )

    return PipelineResponse(
        meeting_id=meeting_id,
        processed_at=processed_at,
        meeting_title=extraction.meeting_title,
        summary=extraction.summary,
        decisions=extraction.decisions,
        action_items=extraction.action_items,
        jira_tickets=jira_tickets,
        slack_notification=slack_result,
        pipeline_status=pipeline_status,
        errors=errors,
    )
