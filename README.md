# HelloAgents Deep Researcher

An end-to-end deep research workspace built with FastAPI, Vue 3, and
HelloAgents. The app turns an open-ended topic into a task plan, runs web
research against configurable search backends, streams progress to the browser,
and produces a source-aware Markdown report.

This repository is prepared as a portfolio project: it includes a runnable
full-stack application, documented architecture, local environment templates,
Windows helper scripts, and CI checks.

## Highlights

- Agentic research pipeline: plan tasks, search the web, summarize each task,
  and synthesize a final report.
- Streaming UX: the frontend consumes server-sent events for live task status,
  source updates, summary chunks, tool-call logs, and final reports.
- Pluggable LLM runtime: supports Ollama, LM Studio, and OpenAI-compatible
  hosted providers such as DeepSeek.
- Search fallback strategy: supports no-key DuckDuckGo/DDGS and Bing RSS,
  with optional Tavily, Perplexity, or SearXNG integrations.
- Local note persistence: task states and final reports can be written through
  HelloAgents NoteTool for traceable intermediate work.
- Production-minded repo setup: secret-safe `.env.example` files, ignored
  runtime artifacts, GitHub Actions CI, and architecture documentation.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | Vue 3, TypeScript, Vite |
| Backend | FastAPI, Pydantic, Uvicorn |
| Agent runtime | HelloAgents, OpenAI-compatible model clients |
| Search | DDGS/DuckDuckGo, Bing RSS, optional Tavily/Perplexity/SearXNG |
| Streaming | Server-sent events |
| Tooling | npm, Python packaging via `pyproject.toml`, GitHub Actions |

## Architecture

The browser sends a research topic to the FastAPI backend. The backend planner
breaks the topic into tasks, each task is searched and summarized, and the final
reporter consolidates task-level evidence into a Markdown report.

```mermaid
flowchart LR
  UI[Vue research workspace] -->|POST /research/stream| API[FastAPI API]
  API --> Planner[PlanningService]
  Planner --> Tasks[Research tasks]
  Tasks --> Search[Search dispatch]
  Search --> Sources[Normalized sources]
  Sources --> Summary[SummarizationService]
  Summary --> Report[ReportingService]
  API -->|SSE events| UI
  Summary -. optional .-> Notes[HelloAgents NoteTool]
  Report -. optional .-> Notes
```

More detail is available in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
Publishing commands are documented in [docs/PUBLISHING.md](docs/PUBLISHING.md).

## Quick Start

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
Copy-Item .env.example .env
```

Edit `backend/.env` and provide your model configuration:

```dotenv
LLM_PROVIDER=custom
LLM_MODEL_ID=deepseek-v4-flash
LLM_API_KEY=your-provider-api-key
LLM_BASE_URL=https://api.deepseek.com
SEARCH_API=duckduckgo
```

Start the backend:

```powershell
.\.venv\Scripts\python.exe src\main.py
```

Health check:

```text
http://localhost:8000/healthz
```

### 2. Frontend

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev -- --host 127.0.0.1 --port 5174
```

Open:

```text
http://127.0.0.1:5174
```

### 3. Windows one-command startup

After installing backend and frontend dependencies, the helper scripts can start
both processes:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-all.ps1
```

Stop both processes:

```powershell
powershell -ExecutionPolicy Bypass -File .\stop-all.ps1
```

## Configuration

Backend settings live in `backend/.env`. The most useful options are:

| Variable | Purpose |
| --- | --- |
| `LLM_PROVIDER` | `ollama`, `lmstudio`, or `custom` |
| `LLM_MODEL_ID` | Model identifier sent to the LLM client |
| `LLM_API_KEY` | Optional API key for hosted providers |
| `LLM_BASE_URL` | OpenAI-compatible API base URL for custom providers |
| `SEARCH_API` | `duckduckgo`, `bing`, `tavily`, `perplexity`, or `searxng` |
| `MAX_WEB_RESEARCH_LOOPS` | Maximum number of planned tasks to execute |
| `ENABLE_NOTES` | Enable or disable NoteTool persistence |
| `NOTES_WORKSPACE` | Local directory for generated notes |

Frontend settings live in `frontend/.env.local`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

## API Surface

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/healthz` | Backend health check |
| `GET` | `/search/backends` | Runtime search backend options |
| `POST` | `/research` | Synchronous research request |
| `POST` | `/research/stream` | Streaming research request over SSE |

## Repository Layout

```text
.
|-- backend/                 # FastAPI app and agent services
|   |-- src/
|   |   |-- agent.py          # Research orchestrator
|   |   |-- main.py           # API entrypoint
|   |   |-- services/         # Planner, search, summarizer, reporter
|   |-- .env.example
|   |-- pyproject.toml
|-- frontend/                # Vue 3 + Vite UI
|   |-- src/
|   |-- .env.example
|   |-- package.json
|-- docs/                    # Architecture and presentation notes
|-- .github/workflows/       # CI checks
|-- start-all.ps1            # Windows local dev helper
|-- stop-all.ps1
```

## Validation

Local checks:

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall src

cd ..\frontend
npm run build
```

CI runs the same baseline checks on push and pull request.

## Portfolio Notes

This project demonstrates practical full-stack AI engineering:

- designing a multi-step agent workflow around clear service boundaries;
- building a real-time browser experience on top of SSE;
- handling external search variability and low-value result filtering;
- keeping API keys, local notes, logs, dependency caches, and generated files
  out of version control;
- documenting installation, architecture, validation, and deployment concerns.

The implementation is adapted from the Datawhale Hello-Agents deep research
reference and extended into a runnable full-stack application.

## License

This repository adapts material from Datawhale Hello-Agents, which is licensed
under Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International.
The project is distributed under the same license. See [LICENSE](LICENSE) and
[NOTICE.md](NOTICE.md).
