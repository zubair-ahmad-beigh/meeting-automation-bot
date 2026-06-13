"""
tests/test_jira_service.py — Unit tests for Jira integration
"""
import pytest
from unittest.mock import patch, MagicMock
import requests

from app.services.jira_service import create_jira_ticket, create_all_tickets
from app.models.schemas import ActionItem, Priority


SAMPLE_ITEM = ActionItem(
    id="ai-001",
    title="Fix payment bug",
    description="Race condition fix needed.",
    assignee="Jake",
    deadline="2026-06-13",
    priority=Priority.CRITICAL,
    labels=["bug", "payment"],
)


@patch("app.services.jira_service.requests.post")
@patch("app.services.jira_service.resolve_assignee_account_id", return_value="acc123")
def test_create_ticket_success(mock_resolve, mock_post):
    mock_response = MagicMock()
    mock_response.status_code = 201
    mock_response.json.return_value = {"key": "ENG-100"}
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    with patch("app.services.jira_service.get_settings") as mock_settings:
        mock_settings.return_value.jira_base_url   = "https://test.atlassian.net"
        mock_settings.return_value.jira_email      = "test@test.com"
        mock_settings.return_value.jira_api_token  = "token123"
        mock_settings.return_value.jira_project_key = "ENG"

        result = create_jira_ticket(SAMPLE_ITEM, 1)

    assert result.status == "created"
    assert result.jira_key == "ENG-100"
    assert result.url == "https://test.atlassian.net/browse/ENG-100"


def test_create_ticket_skipped_when_no_config():
    with patch("app.services.jira_service.get_settings") as mock_settings:
        mock_settings.return_value.jira_base_url  = ""
        mock_settings.return_value.jira_api_token = ""

        result = create_jira_ticket(SAMPLE_ITEM, 1)

    assert result.status == "skipped"


@patch("app.services.jira_service.create_jira_ticket")
def test_create_all_tickets_partial_failure(mock_create):
    items = [SAMPLE_ITEM, SAMPLE_ITEM.model_copy(update={"id": "ai-002", "title": "Another task"})]

    from app.models.schemas import JiraTicketResult
    mock_create.side_effect = [
        JiraTicketResult(action_item_id="ai-001", action_item_title="Fix payment bug",
                         jira_key="ENG-100", url="https://test.atlassian.net/browse/ENG-100", status="created"),
        JiraTicketResult(action_item_id="ai-002", action_item_title="Another task",
                         status="failed", error="Connection error"),
    ]
    results = create_all_tickets(items)

    assert len(results) == 2
    assert results[0].status == "created"
    assert results[1].status == "failed"
