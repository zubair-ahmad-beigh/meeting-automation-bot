<div align="center">

# 🤖 Meeting Automation Bot

### *From transcript to Jira tickets + Slack summary — in seconds*

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Gemini AI](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://aistudio.google.com)
[![Jira](https://img.shields.io/badge/Jira-REST%20API%20v3-0052CC?style=for-the-badge&logo=jira&logoColor=white)](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
[![Slack](https://img.shields.io/badge/Slack-Block%20Kit-4A154B?style=for-the-badge&logo=slack&logoColor=white)](https://api.slack.com/messaging/webhooks)
[![SQLite](https://img.shields.io/badge/SQLite-Async-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)

<br/>

> **Workflow Automation Engineer Challenge** — *Origin Medical Research Lab*

<br/>

**[📖 API Docs](#-api-reference) · [🚀 Quick Start](#-installation) · [⚙️ Configuration](#-environment-variables) · [🎬 Demo](#-sample-workflow)**

<br/>

![MeetingBot Hero](ScreenShot/Screenshot%202026-06-13%20144802.png)

</div>

---

## 📌 Problem Statement

Every team meeting generates a mountain of follow-up work — action items get forgotten, tickets never get created, and meeting decisions vanish into chat histories. Manual post-meeting workflows are:

- ⏱️ **Time-consuming** — manually creating Jira tickets for every action item takes 15–30 minutes per meeting
- ❌ **Error-prone** — manual notes miss items, garble deadlines, and lose context
- 🔀 **Inconsistent** — different people write tickets in different formats with different priorities
- 🕳️ **Invisible** — no central audit trail of what was decided or who is accountable

## 💡 Solution Overview

**Meeting Automation Bot** solves this with a fully automated, AI-powered post-meeting pipeline:

```
📋 Paste Transcript  →  🧠 Gemini Extracts  →  🎫 Jira Tickets  →  💬 Slack Summary  →  📊 Audit Log
```

1. **Paste your transcript** — raw notes, audio transcription, or meeting minutes
2. **Gemini AI analyzes it** — extracts every action item, decision, assignee, deadline, and priority
3. **Jira tickets are created automatically** — one ticket per action item, with priority, labels, and due dates
4. **Slack gets a structured summary** — with clickable Jira ticket links for the whole team
5. **Everything is audited** — full history in SQLite, queryable via REST

**Result:** A 30-minute manual process becomes a 10-second automated pipeline.

---

## 🖼️ Screenshots

### Web Interface — Hero & Input Form

![Web UI Hero](ScreenShot/Screenshot%202026-06-13%20144802.png)

> *The landing page with hero section, feature pills, and meeting transcript input card.*

---

### Transcript Input & Run Pipeline

![Input Form](ScreenShot/Screenshot%202026-06-13%20144820.png)

> *Paste any meeting transcript, set a title, and click **Run Pipeline** — or press `Ctrl + Enter`.*

---

### Meeting History & Audit Log

![History](ScreenShot/Screenshot%202026-06-13%20144829.png)

> *Every processed meeting is logged — pipeline status, Slack status, action item counts, and Jira ticket totals.*

---

### Jira — Auto-Created Tickets

![Jira Tickets](ScreenShot/Screenshot%202026-06-13%20144841.png)

> *Real Jira tasks automatically created from the meeting transcript: KAN-4 through KAN-8 with correct assignees and priorities.*

---

### Slack — Rich Block Kit Notification

![Slack Notification](ScreenShot/Screenshot%202026-06-13%20144854.png)

> *Structured Slack message sent to `#meeting-summary` with AI summary, key decisions, and clickable Jira ticket links.*

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER / CLIENT                               │
│              Web UI  ·  REST API  ·  cURL / Postman                 │
└─────────────────────┬───────────────────────────────────────────────┘
                      │  POST /api/v1/process
                      │  X-API-Key: <token>
                      ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       FastAPI Application                           │
│  ┌──────────────────┐  ┌─────────────────┐  ┌────────────────────┐ │
│  │  Input Validation│  │  API Key Guard  │  │  CORS Middleware   │ │
│  └────────┬─────────┘  └────────┬────────┘  └────────────────────┘ │
│           └───────────────────► │                                   │
│                                 ▼                                   │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                   Pipeline Orchestrator                      │   │
│  │              (app/services/pipeline_service.py)             │   │
│  └──────────┬────────────────────┬───────────────────┬──────────┘   │
│             │                    │                   │              │
│             ▼                    ▼                   ▼              │
│  ┌──────────────────┐ ┌──────────────────┐ ┌─────────────────────┐ │
│  │   NLP Service    │ │   Jira Service   │ │    Slack Service    │ │
│  │  (Gemini AI)     │ │ (REST API v3)    │ │ (Incoming Webhooks) │ │
│  └──────────────────┘ └──────────────────┘ └─────────────────────┘ │
│             │                    │                   │              │
│             └────────────────────┴───────────────────┘              │
│                                  │                                  │
│                                  ▼                                  │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │              SQLite Database  (async + SQLAlchemy)            │  │
│  │          Meetings · Action Items · Tickets · Audit Logs       │  │
│  └───────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
         │                      │                       │
         ▼                      ▼                       ▼
  ┌─────────────┐       ┌──────────────┐      ┌──────────────────┐
  │ Google      │       │  Atlassian   │      │   Slack          │
  │ Gemini API  │       │  Jira Cloud  │      │   Workspace      │
  └─────────────┘       └──────────────┘      └──────────────────┘
```

### Data Flow

```
Meeting Transcript (raw text)
      │
      ▼
[Input Validation] ──► 422 if too short/long
      │
      ▼
[Gemini AI — gemini-2.5-flash]
      ├── meeting_title   (inferred or overridden)
      ├── summary         (3–5 sentence concise summary)
      ├── decisions[]     (confirmed decisions only)
      └── action_items[]
            ├── title, description
            ├── assignee  (name from transcript)
            ├── deadline  (normalized → ISO 8601)
            ├── priority  (Critical / High / Medium / Low)
            └── labels[]
      │
      ├──► [Jira Service]
      │        └── create_issue() × N  (with retry on 429/timeout)
      │
      ├──► [Slack Service]
      │        └── Block Kit message (summary + ticket links)
      │
      └──► [SQLite]  →  persist full audit record
                     →  GET /api/v1/meetings returns last 20
```

---

## ✨ Features

| Feature | Description |
|--------|-------------|
| 🧠 **AI Extraction** | Gemini 2.5 Flash extracts every action item — even implicit ones |
| 🎫 **Jira Automation** | Auto-creates Jira tasks with priority, labels, due dates, and assignee lookup |
| 💬 **Slack Summaries** | Posts rich Block Kit messages with clickable ticket links |
| 📊 **Meeting History** | SQLite audit log of all processed meetings, queryable via REST |
| 🔁 **Retry Logic** | Exponential backoff on all external API calls via `tenacity` |
| 🛡️ **API Key Auth** | `X-API-Key` header guards all write endpoints |
| ✅ **Input Validation** | Configurable min/max transcript length with clear error messages |
| 🌐 **Web Interface** | Clean dark glassmorphism UI — no CLI required |
| 🧪 **Test Suite** | Unit tests for NLP, Jira, and date-parsing services |
| 📝 **Auto API Docs** | Interactive Swagger UI at `/docs`, ReDoc at `/redoc` |

---

## 🛠️ Tech Stack

### Backend
| Technology | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.11+ | Core language |
| **FastAPI** | 0.111 | Async REST API framework |
| **Uvicorn** | 0.30 | ASGI server with hot-reload |
| **Pydantic v2** | 2.7 | Data validation & serialization |
| **pydantic-settings** | 2.3 | Environment variable management |
| **SQLAlchemy** | 2.0 (async) | ORM for database operations |
| **aiosqlite** | 0.20 | Async SQLite driver |
| **tenacity** | 8.3 | Retry logic with exponential backoff |
| **dateparser** | 1.2 | Natural language date normalization |

### External Services
| Service | SDK / Protocol | Purpose |
|---------|---------------|---------|
| **Google Gemini** | `google-generativeai` 0.7 | AI extraction (FREE: 1,500 req/day) |
| **Atlassian Jira** | REST API v3 + `requests` | Ticket creation & assignee lookup |
| **Slack** | Incoming Webhooks + Block Kit | Rich meeting summaries |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **HTML5 + Vanilla JS** | Single-page UI, no build step |
| **Vanilla CSS** | Custom dark glassmorphism design |
| **Google Fonts (Inter)** | Modern typography |

---

## 📂 Project Structure

```
meeting-automation/
│
├── app/                          # Application package
│   ├── main.py                   # FastAPI app, CORS, static files, lifespan
│   ├── config.py                 # pydantic-settings (reads .env)
│   ├── database.py               # Async SQLAlchemy engine + session factory
│   │
│   ├── api/
│   │   └── routes.py             # Endpoints: /health, /process, /meetings
│   │
│   ├── models/
│   │   ├── schemas.py            # Pydantic request/response models
│   │   └── db_models.py          # SQLAlchemy ORM table definitions
│   │
│   ├── services/
│   │   ├── nlp_service.py        # ← Google Gemini AI extraction
│   │   ├── jira_service.py       # ← Jira REST API v3 ticket creation
│   │   ├── slack_service.py      # ← Slack Block Kit webhook notifications
│   │   └── pipeline_service.py   # ← Orchestrates full pipeline
│   │
│   └── utils/
│       ├── date_parser.py        # Normalizes natural language dates → ISO 8601
│       └── logger.py             # Structured logging setup
│
├── frontend/                     # Static web UI (served by FastAPI)
│   ├── index.html                # Single-page shell
│   ├── style.css                 # Dark glassmorphism design system
│   └── app.js                    # Pipeline calls + results rendering
│
├── tests/                        # Unit test suite
│   ├── test_nlp_service.py       # Gemini extraction tests (mocked)
│   ├── test_jira_service.py      # Jira API tests (mocked)
│   └── test_date_parser.py       # Date normalization tests
│
├── ScreenShot/                   # Application screenshots
├── .env                          # Local secrets (git-ignored)
├── .env.example                  # Template — copy and fill values
├── requirements.txt              # Python dependencies
└── meetings.db                   # SQLite DB (auto-created on startup)
```

---

## 🚀 Installation

### Prerequisites

- Python **3.11+** ([download](https://python.org/downloads/))
- A free **Google Gemini API key** — get one at [aistudio.google.com](https://aistudio.google.com/) (no credit card needed)
- *(Optional)* Jira Cloud account + API token
- *(Optional)* Slack workspace + Incoming Webhook URL

### Step 1 — Clone the repository

```bash
git clone https://github.com/yourusername/meeting-automation.git
cd meeting-automation
```

### Step 2 — Create a virtual environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment variables

```bash
cp .env.example .env
# Then edit .env with your credentials
```

### Step 5 — Run the application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open **[http://localhost:8000](http://localhost:8000)** in your browser. 🎉

---

## ⚙️ Environment Variables

```bash
# =====================================================
#  Meeting Automation — Environment Variables
#  Copy .env.example → .env and fill in your values
# =====================================================

# --- Google Gemini (FREE — no credit card!) ---
# Get your key: https://aistudio.google.com/
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-2.5-flash

# --- Jira (optional — tickets skipped if not set) ---
JIRA_BASE_URL=https://yourorg.atlassian.net
JIRA_EMAIL=you@yourorg.com
JIRA_API_TOKEN=your-jira-api-token-here
JIRA_PROJECT_KEY=ENG

# --- Slack (optional — notification skipped if not set) ---
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL

# --- App ---
APP_ENV=development
API_KEY=your-strong-secret-key-here
DATABASE_URL=sqlite+aiosqlite:///./meetings.db

# --- Behaviour ---
MAX_TRANSCRIPT_LENGTH=50000
MIN_TRANSCRIPT_LENGTH=50
```

### Variable Reference

| Variable | Required | Default | Description |
|----------|:--------:|---------|-------------|
| `GEMINI_API_KEY` | ✅ | — | Google AI Studio API key |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Model name |
| `JIRA_BASE_URL` | No | `""` | Your Atlassian domain |
| `JIRA_EMAIL` | No | `""` | Jira account email |
| `JIRA_API_TOKEN` | No | `""` | Jira API token (not your password) |
| `JIRA_PROJECT_KEY` | No | `ENG` | Jira project key for new issues |
| `SLACK_WEBHOOK_URL` | No | `""` | Incoming webhook URL |
| `API_KEY` | No | `dev-secret-key-123` | REST API authentication key |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///./meetings.db` | Async DB connection string |
| `MAX_TRANSCRIPT_LENGTH` | No | `50000` | Max character limit |
| `MIN_TRANSCRIPT_LENGTH` | No | `50` | Minimum character requirement |

> **💡 Tip:** Jira and Slack are **fully optional**. With only a Gemini key, the app extracts action items and returns structured JSON — tickets/notifications will be marked `skipped`.

---

## ▶️ Running the Application

```bash
# Development (hot-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production (multiple workers)
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000

# Run tests
python -m pytest tests/ -v

# Run tests with coverage
python -m pytest tests/ -v --cov=app --cov-report=term-missing
```

### Available URLs

| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | Web UI |
| `http://localhost:8000/docs` | Swagger / OpenAPI interactive docs |
| `http://localhost:8000/redoc` | ReDoc API documentation |
| `http://localhost:8000/api/v1/health` | Health check |

---

## 📖 API Reference

All endpoints (except `/health`) require the `X-API-Key` header.

### `GET /api/v1/health`
```bash
curl http://localhost:8000/api/v1/health
# → {"status": "ok", "service": "meeting-automation"}
```

### `POST /api/v1/process` — Run the Full Pipeline

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/process \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-secret-key-123" \
  -d '{
    "transcript": "Sarah: Fix the payment bug by Friday. Jake, can you own it?\nJake: Yes, I will have it done.",
    "meeting_title": "Q2 Engineering Sync",
    "attendees": ["Sarah", "Jake"]
  }'
```

**Response:**
```json
{
  "meeting_id": "a1b2c3d4-...",
  "meeting_title": "Q2 Engineering Sync",
  "pipeline_status": "success",
  "processed_at": "2026-06-13T08:00:00Z",
  "summary": "The team discussed the critical payment bug...",
  "decisions": ["Payment fix to be treated as P1 priority"],
  "action_items": [
    {
      "id": "ai-001",
      "title": "Fix payment gateway race condition",
      "assignee": "Jake",
      "deadline": "2026-06-14",
      "priority": "Critical",
      "labels": ["backend", "payment"]
    }
  ],
  "jira_tickets": [
    {
      "action_item_id": "ai-001",
      "jira_key": "ENG-42",
      "url": "https://yourorg.atlassian.net/browse/ENG-42",
      "status": "created"
    }
  ],
  "slack_notification": {
    "status": "sent",
    "sent_at": "2026-06-13T08:00:01Z"
  }
}
```

### `GET /api/v1/meetings` — Meeting History
```bash
curl http://localhost:8000/api/v1/meetings \
  -H "X-API-Key: dev-secret-key-123"
```

---

## 🎬 Sample Workflow

**Input — a real meeting transcript:**

```
Zubair: Ahmad, we need to complete the Jira integration by Friday.
Ahmad:  I will handle that. I'll also write setup documentation.
Zubair: Great. I'll work on the Gemini API integration and prepare
        the final presentation with screenshots.
Ahmad:  We should also test the complete workflow before submitting.
Zubair: Agreed. Let's schedule final testing for Saturday evening.
Ahmad:  The project will include Jira integration, Slack notifications,
        and AI-based action item extraction. Sounds good.
Meeting Ended.
```

**Jira — 5 tickets auto-created:**

![Jira Auto-Created Tickets](ScreenShot/Screenshot%202026-06-13%20144841.png)

**Slack — Rich notification sent to `#meeting-summary`:**

![Slack Notification](ScreenShot/Screenshot%202026-06-13%20144854.png)

**Web UI — History panel showing audit log:**

![Meeting History](ScreenShot/Screenshot%202026-06-13%20144829.png)

---

## 🔌 API Integrations

### 🧠 Google Gemini AI

| Detail | Value |
|--------|-------|
| SDK | `google-generativeai` 0.7.2 |
| Model | `gemini-2.5-flash` |
| Free Tier | 1,500 requests/day, 15 req/min — **no credit card** |
| Retry | 3 attempts with exponential backoff (2s → 10s) |
| Output | Forced JSON via `response_mime_type="application/json"` |
| Prompt | Structured system prompt with strict JSON schema |

**Get a free key:** [aistudio.google.com](https://aistudio.google.com/) → "Get API Key"

---

### 🎫 Atlassian Jira REST API v3

| Detail | Value |
|--------|-------|
| Auth | HTTP Basic Auth (email + API token) |
| Create Endpoint | `POST /rest/api/3/issue` |
| Assignee Lookup | `GET /rest/api/3/user/search?query=name` |
| Rate Limiting | Reads `Retry-After` header on 429 responses |
| Retry | 3 attempts on Timeout / ConnectionError |
| Labels | Auto-tags all tickets with `meeting-auto` + AI-inferred labels |

**Get an API token:** [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)

---

### 💬 Slack Incoming Webhooks

| Detail | Value |
|--------|-------|
| Protocol | HTTPS POST to webhook URL |
| Format | Block Kit (rich, interactive message layout) |
| Block limit | 50 blocks enforced (handled in code) |
| Retry | 2 attempts on Timeout / ConnectionError |
| Content | Header · Summary · Key Decisions · Jira Links · Footer |

**Create a webhook:** Slack → Settings → Incoming Webhooks → Add New

---

## 🔄 Pipeline Status Reference

| `pipeline_status` | Meaning |
|-------------------|---------|
| `success` | All steps completed — AI ✅ Jira ✅ Slack ✅ |
| `partial` | AI succeeded, but Jira or Slack had failures/skips |
| `failed` | AI extraction itself failed |

| Ticket `status` | Meaning |
|-----------------|---------|
| `created` | Jira issue created successfully |
| `failed` | API call failed (see `error` field) |
| `skipped` | Jira not configured |

| Slack `status` | Meaning |
|----------------|---------|
| `sent` | Webhook succeeded |
| `failed` | HTTP error on webhook call |
| `skipped` | `SLACK_WEBHOOK_URL` not set |

---

## 🛡️ Error Handling & Edge Cases

| Scenario | Behavior |
|----------|----------|
| Transcript < 50 chars | `422 Unprocessable Entity` with message |
| Transcript > 50,000 chars | `422 Unprocessable Entity` with message |
| Gemini API failure | 3 retries with backoff → `500` if all fail |
| Jira 429 Rate Limit | Reads `Retry-After` header, sleeps, retries |
| Jira connection timeout | 3 retries → ticket marked `failed`, pipeline continues |
| Slack webhook failure | 2 retries → result marked `failed`, pipeline continues |
| Assignee not found in Jira | Ticket created unassigned, warning logged |
| Gemini returns Markdown | Stripped automatically before JSON parsing |
| Gemini returns invalid priority | Defaults to `Medium` |
| Deadline not mentioned | Stored as `null`, no deadline set on Jira ticket |
| Missing `X-API-Key` header | `403 Forbidden` |
| DB write failure | Logged; API response still returned |

> **Key design principle:** Jira and Slack failures are **non-blocking**. The pipeline always returns a result — each step reports its own status independently.

---

## 🔐 Security Considerations

- **API Key Auth** — `X-API-Key` header on all write endpoints; rotate in production
- **Secrets in `.env`** — never hardcoded; `.env` is in `.gitignore`
- **CORS** — currently `allow_origins=["*"]` for dev; restrict to your domain in production
- **Jira Token** — uses scoped API token, not your Atlassian password; can be revoked independently
- **Slack Webhook** — treat as a secret; anyone with the URL can post to your channel
- **Input Length Limits** — prevents abuse via oversized payloads
- **No PII in Logs** — transcript content is never logged at INFO level; only metadata (title, char count)
- **SQLite in Dev** — consider PostgreSQL for multi-instance or high-volume production deployments

---

## 🚀 Future Improvements

- [ ] **Audio Input** — Whisper / AssemblyAI for direct `.mp3` / `.wav` processing
- [ ] **Microsoft Teams** — Extend Slack service for Teams adaptive card webhooks
- [ ] **Linear / GitHub Issues** — Alternatives to Jira for GitHub-native teams
- [ ] **Google Meet / Zoom Integration** — Auto-fetch transcripts from recording platforms
- [ ] **Email Digest** — Meeting summary via SendGrid for non-Slack teams
- [ ] **Multi-language Support** — Prompt config for non-English transcripts
- [ ] **PostgreSQL Backend** — Production-grade DB with proper connection pooling
- [ ] **Docker / Docker Compose** — One-command containerized setup
- [ ] **OAuth / SSO** — Replace static API key with proper user authentication
- [ ] **Analytics Dashboard** — Visualize trends: meetings/week, action item completion rates
- [ ] **GitHub Actions CI/CD** — Automated test + deploy pipeline
- [ ] **Recurring Meeting Linking** — Track carry-over action items across repeated meetings

---

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all tests
python -m pytest tests/ -v

# With HTML coverage report
python -m pytest tests/ --cov=app --cov-report=html

# Specific module
python -m pytest tests/test_nlp_service.py -v
python -m pytest tests/test_jira_service.py -v
python -m pytest tests/test_date_parser.py -v
```

| Test File | What It Covers |
|-----------|----------------|
| `test_nlp_service.py` | Gemini response parsing, priority normalization, malformed JSON handling |
| `test_jira_service.py` | Ticket creation, assignee resolution, skip-when-unconfigured, error paths |
| `test_date_parser.py` | Natural language date normalization, null handling, invalid inputs |

---

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/your-feature`
3. **Code** with type hints and docstrings
4. **Test** your changes: `python -m pytest tests/ -v`
5. **Commit** with conventional messages: `feat: add Teams support`
6. **Push** and open a Pull Request against `main`

### Commit Convention

| Prefix | Use For |
|--------|---------|
| `feat:` | New feature |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `refactor:` | Code restructure, no behavior change |
| `test:` | Adding or updating tests |
| `chore:` | Build / tooling |

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

| | |
|--|--|
| [Google AI Studio](https://aistudio.google.com/) | Free Gemini API tier that makes this project accessible |
| [FastAPI](https://fastapi.tiangolo.com/) | Elegant async Python API framework with auto OpenAPI docs |
| [Atlassian Jira REST API v3](https://developer.atlassian.com/cloud/jira/platform/rest/v3/) | Comprehensive issue management API |
| [Slack Block Kit](https://api.slack.com/block-kit) | Rich, composable Slack message format |
| [tenacity](https://github.com/jd/tenacity) | Clean, declarative retry logic |
| [pydantic v2](https://docs.pydantic.dev/) | Runtime validation that caught countless edge cases |
| **Origin Medical Research Lab** | Workflow Automation Engineer Challenge brief |

---

<div align="center">

**Built with ❤️ for the Origin Medical Research Lab — Workflow Automation Engineer Challenge**

[![GitHub](https://img.shields.io/badge/GitHub-beighzubair35-181717?style=flat-square&logo=github)](https://github.com/beighzubair35)

*If this project helped you, please give it a ⭐*

</div>
