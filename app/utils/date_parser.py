"""
app/utils/date_parser.py — Normalise natural-language dates to ISO format
Examples: "next Friday" → "2026-06-19", "by end of month" → "2026-06-30"
"""
from datetime import datetime, timezone
import dateparser


def normalize_deadline(raw: str | None) -> str | None:
    """
    Converts a natural language date string to ISO 8601 (YYYY-MM-DD).
    Returns None if input is None or unparseable.
    """
    if not raw or raw.strip().lower() in ("", "none", "null", "n/a", "tbd"):
        return None

    parsed = dateparser.parse(
        raw,
        settings={
            "PREFER_DATES_FROM": "future",
            "RETURN_AS_TIMEZONE_AWARE": False,
        },
    )
    if parsed:
        return parsed.strftime("%Y-%m-%d")
    return None
