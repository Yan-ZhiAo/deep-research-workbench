# Deployment Notes

This project is optimized for local demonstration, but the two halves can be
deployed independently.

## Backend

Use a Python host that supports long-running FastAPI apps and streaming
responses.

```powershell
cd backend
python -m pip install -e .
python -m uvicorn main:app --app-dir src --host 0.0.0.0 --port 8000
```

Set environment variables from `backend/.env.example` in the hosting platform.
Keep API keys in the platform secret manager.

## Frontend

Build the static site with Vite:

```powershell
cd frontend
npm ci
npm run build
```

Set `VITE_API_BASE_URL` to the public backend URL before building.

## GitHub Repository Presentation

Recommended repository metadata:

- Description: `Full-stack deep research assistant with FastAPI, Vue, SSE, and HelloAgents`
- Topics: `fastapi`, `vue`, `vite`, `typescript`, `agent`, `deep-research`,
  `llm`, `sse`, `helloagents`
- Visibility: public for portfolio use, private if API keys or proprietary
  material might accidentally be added later.

Before publishing, confirm that `backend/.env`, `frontend/.env.local`,
`backend/notes/`, `logs/`, `.run/`, `.venv/`, `node_modules/`, and `__pycache__/`
are not staged.
