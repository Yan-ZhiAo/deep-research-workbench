# Architecture

HelloAgents Deep Researcher is split into a Vue frontend and a FastAPI backend.
The backend owns all model, search, and note-tool work; the frontend focuses on
research input, live progress, source inspection, and report rendering.

## Request Flow

1. The user submits a topic from the Vue interface.
2. `POST /research/stream` creates a `DeepResearchAgent`.
3. `PlanningService` asks the planner agent to turn the topic into TODO items.
4. Each task runs through `dispatch_search`, which normalizes configured search
   providers and filters low-value results.
5. `SummarizationService` builds a task-specific summary from the gathered
   source context.
6. `ReportingService` consolidates completed task summaries into the final
   Markdown report.
7. The API streams progress, task updates, sources, summary chunks, tool calls,
   and the final report back to the browser as SSE events.

## Backend Components

| File | Role |
| --- | --- |
| `backend/src/main.py` | FastAPI app, request models, routes, SSE response |
| `backend/src/config.py` | Environment-driven runtime configuration |
| `backend/src/agent.py` | End-to-end research orchestration |
| `backend/src/services/planner.py` | Topic-to-task planning |
| `backend/src/services/search.py` | Search provider selection, fallback, cleanup |
| `backend/src/services/summarizer.py` | Per-task summary generation |
| `backend/src/services/reporter.py` | Final report synthesis |
| `backend/src/services/tool_events.py` | Tool-call event tracking for UI streaming |

## Frontend Components

| File | Role |
| --- | --- |
| `frontend/src/App.vue` | Research form, task board, source panels, report view |
| `frontend/src/services/api.ts` | API client and SSE parser |
| `frontend/src/style.css` | Global base styles |

## Streaming Event Types

The backend may emit:

- `status` for human-readable progress updates.
- `todo_list` for planned tasks.
- `task_status` for task lifecycle changes.
- `sources` for task-level source payloads.
- `task_summary_chunk` for streamed summary text.
- `tool_call`-style tracker events for NoteTool activity.
- `report_note` when the final report is persisted.
- `final_report` with the completed Markdown report.
- `done` when streaming is complete.

## Runtime Boundaries

- `.env` files are local-only and ignored by git.
- `backend/notes/`, `logs/`, `.run/`, virtual environments, and dependency
  caches are runtime artifacts and are not part of source control.
- The frontend only talks to the backend API; API keys never need to be exposed
  to browser code.
