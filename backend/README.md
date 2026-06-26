# Backend

FastAPI backend for HelloAgents Deep Researcher.

## Responsibilities

- Exposes health, search backend discovery, synchronous research, and streaming
  research endpoints.
- Builds runtime configuration from environment variables.
- Orchestrates the planner, search dispatcher, summarizer, reporter, and
  optional NoteTool persistence.
- Streams structured progress events to the Vue frontend over server-sent
  events.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
Copy-Item .env.example .env
.\.venv\Scripts\python.exe src\main.py
```

## Environment

Use `.env.example` as the template for `.env`. Never commit `.env`, because it
may contain provider API keys.

```dotenv
LLM_PROVIDER=custom
LLM_MODEL_ID=deepseek-v4-flash
LLM_API_KEY=your-provider-api-key
LLM_BASE_URL=https://api.deepseek.com
SEARCH_API=duckduckgo
```

## Checks

```powershell
.\.venv\Scripts\python.exe -m compileall src
```
