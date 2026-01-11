# The Autonomous Enterprise Analyst (Capstone)

Multi-agent system that:
- researches a company via web search,
- analyzes an uploaded financial PDF,
- drafts an investment memo,
- self-critiques for hallucinations,
- exposes a simple FastAPI endpoint (Slack/Discord integration stubs ready).

## Quickstart (Windows / PowerShell)

1) Create & activate venv
- `py -3.12 -m venv .venv`
- `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- `.\.venv\Scripts\Activate.ps1`

2) Install deps
- `python -m pip install -r requirements.txt`

3) Configure env
- Copy `.env.example` to `.env` and fill in `OPENAI_API_KEY`.

4) Run API
- `python -m uvicorn aea.api.app:app --reload --port 8000`

5) Use it
- Open `http://127.0.0.1:8000/docs`
- Call `POST /analyze` with a PDF upload and company name.

## Slack / Discord (stubs)

These endpoints are wired and log incoming payloads to `logs/admin.log`:

- Slack Events: `POST /integrations/slack/events`
- Slack Slash Command: `POST /integrations/slack/command`
- Discord Webhook: `POST /integrations/discord/webhook`

Configure Slack signing verification via `SLACK_SIGNING_SECRET`.

## Notes
- Web search uses Tavily if `TAVILY_API_KEY` is set.
- This project uses LangGraph for orchestration and Pydantic for structured outputs.
- The workflow includes a bounded revise loop driven by the self-critique verdict.
