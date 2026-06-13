"""
app/services/jira_service.py — Jira REST API v3 integration
Creates issues for each extracted action item.
"""
import os
import requests
from requests.auth import HTTPBasicAuth
from tenacity import (
    retry, stop_after_attempt, wait_exponential,
    retry_if_exception_type, before_sleep_log
)
import logging

from app.config import get_settings
from app.models.schemas import ActionItem, JiraTicketResult
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _build_auth_headers(settings) -> tuple:
    auth = HTTPBasicAuth(settings.jira_email, settings.jira_api_token)
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    return auth, headers


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=8),
    retry=retry_if_exception_type((requests.Timeout, requests.ConnectionError)),
    reraise=True,
)
def _post_jira(url: str, payload: dict, auth, headers: dict) -> dict:
    resp = requests.post(url, json=payload, auth=auth, headers=headers, timeout=15)
    if resp.status_code == 429:
        retry_after = int(resp.headers.get("Retry-After", 5))
        logger.warning("Jira rate limited — waiting %ds", retry_after)
        import time; time.sleep(retry_after)
        resp = requests.post(url, json=payload, auth=auth, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp.json()


def resolve_assignee_account_id(name: str | None, settings) -> str | None:
    """
    Looks up Jira accountId by display name or email fragment.
    Returns None if not found (ticket will be created unassigned).
    """
    if not name or not settings.jira_base_url:
        return None
    try:
        auth, headers = _build_auth_headers(settings)
        url = f"{settings.jira_base_url}/rest/api/3/user/search"
        resp = requests.get(url, params={"query": name}, auth=auth, headers=headers, timeout=10)
        if resp.ok:
            users = resp.json()
            if users:
                logger.info("Resolved '%s' → accountId %s", name, users[0]["accountId"])
                return users[0]["accountId"]
    except Exception as e:
        logger.warning("Could not resolve assignee '%s': %s", name, e)
    return None


def create_jira_ticket(action_item: ActionItem, index: int) -> JiraTicketResult:
    """
    Creates a single Jira issue for the given action item.
    Returns a JiraTicketResult with status 'created' or 'failed'.
    """
    settings = get_settings()
    item_id = action_item.id or f"ai-{index:03d}"

    # ── Guard: no Jira config ──────────────────────────────────
    if not settings.jira_base_url or not settings.jira_api_token:
        logger.warning("Jira not configured — skipping ticket for '%s'", action_item.title)
        return JiraTicketResult(
            action_item_id=item_id,
            action_item_title=action_item.title,
            status="skipped",
            error="Jira credentials not configured",
        )

    auth, headers = _build_auth_headers(settings)
    account_id = resolve_assignee_account_id(action_item.assignee, settings)

    description_content = [
        {
            "type": "paragraph",
            "content": [{"type": "text", "text": action_item.description or action_item.title}]
        }
    ]
    if action_item.assignee:
        description_content.append({
            "type": "paragraph",
            "content": [{"type": "text", "text": f"Assignee mentioned in meeting: {action_item.assignee}"}]
        })

    payload = {
        "fields": {
            "project":     {"key": settings.jira_project_key},
            "summary":     action_item.title[:255],          # Jira max 255 chars
            "description": {
                "type":    "doc",
                "version": 1,
                "content": description_content,
            },
            "issuetype":   {"name": "Task"},
            "priority":    {"name": action_item.priority.value},
            "labels":      ["meeting-auto"] + (action_item.labels or []),
        }
    }

    if account_id:
        payload["fields"]["assignee"] = {"accountId": account_id}
    if action_item.deadline:
        payload["fields"]["duedate"] = action_item.deadline

    try:
        data = _post_jira(
            f"{settings.jira_base_url}/rest/api/3/issue",
            payload, auth, headers
        )
        key = data["key"]
        url = f"{settings.jira_base_url}/browse/{key}"
        logger.info("Created Jira ticket %s for '%s'", key, action_item.title)
        return JiraTicketResult(
            action_item_id=item_id,
            action_item_title=action_item.title,
            jira_key=key,
            url=url,
            status="created",
        )
    except Exception as exc:
        logger.error("Failed to create Jira ticket for '%s': %s", action_item.title, exc)
        return JiraTicketResult(
            action_item_id=item_id,
            action_item_title=action_item.title,
            status="failed",
            error=str(exc),
        )


def create_all_tickets(action_items: list[ActionItem]) -> list[JiraTicketResult]:
    """
    Creates Jira tickets for all action items.
    Never raises — failed items are captured in the result with status='failed'.
    """
    results = []
    for idx, item in enumerate(action_items):
        result = create_jira_ticket(item, idx + 1)
        results.append(result)
    return results
