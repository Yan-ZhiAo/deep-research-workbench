# 发布到 GitHub

本地仓库提交完成后即可发布到 GitHub。

## 新建仓库

```powershell
gh repo create deep-research-workbench --public --source . --remote origin --push
```

如果希望先检查线上内容，可以把 `--public` 换成 `--private`。

## 绑定已有空仓库

```powershell
git remote add origin https://github.com/<your-user>/deep-research-workbench.git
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

- Description: `全栈深度研究工作台：FastAPI + Vue 3 + SSE，支持多模型配置、可插拔搜索后端和 Markdown 报告生成。`
- Topics: `fastapi`, `vue`, `vite`, `typescript`, `ai-agent`, `deep-research`,
  `llm`, `sse`, `research-assistant`, `search`
