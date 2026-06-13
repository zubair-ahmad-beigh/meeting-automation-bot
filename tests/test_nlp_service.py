"""
tests/test_nlp_service.py — Unit tests for NLP extraction
Uses mock to avoid real OpenAI API calls.
"""
import json
import pytest
from unittest.mock import patch, MagicMock

from app.services.nlp_service import extract_from_transcript
from app.models.schemas import Priority


MOCK_LLM_RESPONSE = {
    "meeting_title": "Q2 Engineering Sync",
    "summary": "The team discussed the payment gateway bug and mobile MVP scope.",
    "decisions": [
        "Social sharing cut from mobile MVP",
        "All PRs require 2 approvals"
    ],
    "action_items": [
        {
            "title": "Fix race condition in payment endpoint",
            "description": "Root cause identified. Fix by Friday.",
            "assignee": "Jake",
            "deadline": "2026-06-13",
            "priority": "Critical",
            "labels": ["bug", "payment"]
        },
        {
            "title": "Add loading spinner to checkout UI",
            "description": "Frontend UX improvement.",
            "assignee": "Priya",
            "deadline": "2026-06-11",
            "priority": "High",
            "labels": ["frontend"]
        }
    ]
}


@patch("app.services.nlp_service._call_openai")
def test_extract_returns_meeting_extraction(mock_call):
    mock_call.return_value = MOCK_LLM_RESPONSE
    result = extract_from_transcript("Some meeting content here about tasks.")

    assert result.meeting_title == "Q2 Engineering Sync"
    assert len(result.action_items) == 2
    assert len(result.decisions) == 2
    assert result.action_items[0].priority == Priority.CRITICAL
    assert result.action_items[0].assignee == "Jake"
    assert result.action_items[0].deadline == "2026-06-13"


@patch("app.services.nlp_service._call_openai")
def test_extract_handles_missing_deadline(mock_call):
    response = dict(MOCK_LLM_RESPONSE)
    response["action_items"] = [{
        "title": "Task without deadline",
        "description": "",
        "assignee": "Alice",
        "deadline": None,
        "priority": "Medium",
        "labels": []
    }]
    mock_call.return_value = response
    result = extract_from_transcript("Meeting content.")

    assert result.action_items[0].deadline is None


@patch("app.services.nlp_service._call_openai")
def test_extract_handles_invalid_priority(mock_call):
    response = dict(MOCK_LLM_RESPONSE)
    response["action_items"] = [{
        "title": "Task with bad priority",
        "description": "",
        "assignee": None,
        "deadline": None,
        "priority": "SUPER_URGENT",  # Invalid
        "labels": []
    }]
    mock_call.return_value = response
    result = extract_from_transcript("Meeting content.")

    # Should default to Medium
    assert result.action_items[0].priority == Priority.MEDIUM


@patch("app.services.nlp_service._call_openai")
def test_extract_override_title(mock_call):
    mock_call.return_value = MOCK_LLM_RESPONSE
    result = extract_from_transcript("Meeting content.", override_title="Custom Title")
    assert result.meeting_title == "Custom Title"


@patch("app.services.nlp_service._call_openai")
def test_extract_empty_action_items(mock_call):
    response = dict(MOCK_LLM_RESPONSE)
    response["action_items"] = []
    mock_call.return_value = response
    result = extract_from_transcript("Meeting content.")

    assert result.action_items == []
