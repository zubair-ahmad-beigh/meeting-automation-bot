"""
app/services/nlp_service.py — LLM extraction using Google Gemini (FREE tier)
Model: gemini-1.5-flash — 1,500 requests/day FREE, no credit card needed.
Get your free key at: https://aistudio.google.com/
"""
import json
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import get_settings
from app.models.schemas import ActionItem, MeetingExtraction, Priority
from app.utils.logger import get_logger
from app.utils.date_parser import normalize_deadline

logger = get_logger(__name__)

# ─────────────────────────────────────────────────────
# SYSTEM PROMPT
# ─────────────────────────────────────────────────────

SYSTEM_PROMPT = """
You are an expert meeting analyst. Analyze the meeting transcript provided and extract structured information.

Return a JSON object with EXACTLY this schema (no extra fields, no markdown, just raw JSON):
{
  "meeting_title": "string — infer from context if not explicitly stated",
  "summary": "string — concise 3-5 sentence summary of the meeting",
  "decisions": ["array of key decisions made in the meeting"],
  "action_items": [
    {
      "title": "short, clear task title",
      "description": "detailed description of what needs to be done",
      "assignee": "person's name or null if unclear",
      "deadline": "natural language deadline or null (e.g. 'next Friday', 'June 30')",
      "priority": "Low | Medium | High | Critical",
      "labels": ["relevant", "tags"]
    }
  ]
}

Rules:
- Extract EVERY action item, even implicit ones
- Priority: Critical=blocking/P1, High=important with deadline, Medium=normal, Low=nice-to-have
- If multiple people share a task, create one item per person
- NEVER invent deadlines — use null if not mentioned
- decisions[] should only contain clear, confirmed decisions (not action items)
- Respond with ONLY valid JSON. No markdown code blocks, no explanation, no extra text.
"""


# ─────────────────────────────────────────────────────
# GEMINI API CALL WITH RETRY
# ─────────────────────────────────────────────────────

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(Exception),
    reraise=True,
)
def _call_gemini(model, transcript: str) -> dict:
    """Calls Gemini API and returns parsed JSON dict."""
    prompt = f"{SYSTEM_PROMPT}\n\nAnalyze this meeting transcript:\n\n{transcript}"

    response = model.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.2,
            response_mime_type="application/json",   # Force JSON output
        ),
    )

    raw_text = response.text.strip()

    # Strip markdown code fences if Gemini adds them anyway
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()
    if raw_text.endswith("```"):
        raw_text = raw_text.rsplit("```", 1)[0].strip()

    return json.loads(raw_text)


# ─────────────────────────────────────────────────────
# MAIN EXTRACTION FUNCTION
# ─────────────────────────────────────────────────────

def extract_from_transcript(
    transcript: str,
    override_title: str | None = None,
) -> MeetingExtraction:
    """
    Main entry point: sends transcript to Gemini, validates & returns structured data.
    FREE tier: gemini-1.5-flash — 1,500 requests/day, 15 requests/min.
    """
    settings = get_settings()

    # Configure Gemini client
    genai.configure(api_key=settings.gemini_api_key)
    model = genai.GenerativeModel(settings.gemini_model)

    logger.info(
        "Sending transcript to Gemini %s (%d chars)…",
        settings.gemini_model, len(transcript)
    )

    try:
        raw = _call_gemini(model, transcript)
    except Exception as exc:
        logger.error("Gemini extraction failed: %s", exc)
        raise

    # ── Normalise action items ──────────────────────────────────
    action_items: list[ActionItem] = []
    for idx, item in enumerate(raw.get("action_items", [])):
        try:
            priority_raw = item.get("priority", "Medium")
            try:
                priority = Priority(priority_raw)
            except ValueError:
                priority = Priority.MEDIUM

            deadline = normalize_deadline(item.get("deadline"))

            action_items.append(ActionItem(
                id=f"ai-{idx + 1:03d}",
                title=item.get("title", "Untitled Task"),
                description=item.get("description", ""),
                assignee=item.get("assignee"),
                deadline=deadline,
                priority=priority,
                labels=item.get("labels", []),
            ))
        except Exception as e:
            logger.warning("Skipping malformed action item %d: %s", idx, e)

    result = MeetingExtraction(
        meeting_title=override_title or raw.get("meeting_title", "Untitled Meeting"),
        summary=raw.get("summary", "No summary available."),
        decisions=raw.get("decisions", []),
        action_items=action_items,
    )

    logger.info(
        "✅ Gemini extraction complete: %d action items, %d decisions",
        len(result.action_items),
        len(result.decisions),
    )
    return result
