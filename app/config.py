"""
app/config.py — Centralised settings using pydantic-settings
All values come from environment variables / .env file.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Google Gemini (FREE — get key at aistudio.google.com)
    gemini_api_key: str = "your-gemini-api-key"
    gemini_model: str = "gemini-1.5-flash"

    # Jira
    jira_base_url: str = ""
    jira_email: str = ""
    jira_api_token: str = ""
    jira_project_key: str = "ENG"

    # Slack
    slack_webhook_url: str = ""

    # App
    app_env: str = "development"
    api_key: str = "dev-secret-key-123"
    database_url: str = "sqlite+aiosqlite:///./meetings.db"

    # Behaviour
    max_transcript_length: int = 50000
    min_transcript_length: int = 50

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
