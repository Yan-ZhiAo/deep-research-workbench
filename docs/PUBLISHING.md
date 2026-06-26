# Publishing to GitHub

The local repository is ready for GitHub once the files are committed.

## Option A: GitHub CLI

Install GitHub CLI:

```powershell
winget install --id GitHub.cli
```

Authenticate:

```powershell
gh auth login
```

Create a new public portfolio repository and push:

```powershell
gh repo create helloagents-deepresearch --public --source . --remote origin --push
```

Use `--private` instead of `--public` if you want to review the repository
online before making it visible.

## Option B: Existing Empty Repository

Create an empty repository on GitHub, then connect and push:

```powershell
git remote add origin https://github.com/<your-user>/helloagents-deepresearch.git
git push -u origin main
```

## Pre-Push Checklist

```powershell
git status --ignored -sb
```

Confirm these paths are ignored and not staged:

- `backend/.env`
- `frontend/.env.local`
- `backend/notes/`
- `logs/`
- `.run/`
- `backend/.venv/`
- `frontend/node_modules/`
- `frontend/dist/`
- `__pycache__/`

Suggested repository metadata:

- Description: `Full-stack deep research assistant with FastAPI, Vue, SSE, and HelloAgents`
- Topics: `fastapi`, `vue`, `vite`, `typescript`, `agent`, `deep-research`,
  `llm`, `sse`, `helloagents`
