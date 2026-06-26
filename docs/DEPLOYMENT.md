# 部署说明

项目前后端可以独立部署。后端需要支持长时间运行的 FastAPI 应用和流式响应；前端是 Vite 构建出的静态资源。

## 后端

```powershell
cd backend
python -m pip install -e .
python -m uvicorn main:app --app-dir src --host 0.0.0.0 --port 8000
```

在托管平台中按 `backend/.env.example` 配置环境变量。API Key 应放入平台密钥管理能力，不要写入代码仓库。

## 前端

```powershell
cd frontend
npm ci
npm run build
```

构建前请把 `VITE_API_BASE_URL` 设置为后端公网地址。

## GitHub 仓库展示建议

- Description: `全栈深度研究工作台：FastAPI + Vue 3 + SSE，支持多模型配置、可插拔搜索后端和 Markdown 报告生成。`
- Topics: `fastapi`, `vue`, `vite`, `typescript`, `ai-agent`, `deep-research`, `llm`, `sse`, `research-assistant`, `search`
- Visibility: 如需公开演示，发布前确认本地密钥和运行产物未进入提交。

发布前确认 `backend/.env`、`frontend/.env.local`、`backend/notes/`、`logs/`、`.run/`、`.venv/`、`node_modules/`、`frontend/dist/` 和 `__pycache__/` 未被暂存。
