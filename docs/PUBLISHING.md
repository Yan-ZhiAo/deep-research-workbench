# 发布到 GitHub

本地仓库提交完成后即可发布到 GitHub。该项目建议作为公开求职作品集仓库展示。

## 方案 A：GitHub CLI

安装 GitHub CLI：

```powershell
winget install --id GitHub.cli
```

登录 GitHub：

```powershell
gh auth login
```

创建公开作品集仓库并推送：

```powershell
gh repo create helloagents-deepresearch --public --source . --remote origin --push
```

如果希望先在线检查，再改为公开，可以把 `--public` 换成 `--private`。

## 方案 B：已有空仓库

先在 GitHub 创建空仓库，再绑定远程并推送：

```powershell
git remote add origin https://github.com/<your-user>/helloagents-deepresearch.git
git push -u origin main
```

## 推送前检查

```powershell
git status --ignored -sb
```

确认以下路径已被忽略，且不会进入提交：

- `backend/.env`
- `frontend/.env.local`
- `backend/notes/`
- `logs/`
- `.run/`
- `backend/.venv/`
- `frontend/node_modules/`
- `frontend/dist/`
- `__pycache__/`

建议的 GitHub 仓库元数据：

- Description: `全栈 AI 深度研究助手：FastAPI + Vue 3 + SSE + HelloAgents，支持多模型与可插拔搜索后端，适合作为求职作品集项目。`
- Topics: `fastapi`, `vue`, `vite`, `typescript`, `ai-agent`, `deep-research`,
  `llm`, `sse`, `helloagents`, `portfolio`
