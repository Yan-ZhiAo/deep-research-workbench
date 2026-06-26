# 部署说明

本项目优先服务于本地演示和求职作品集展示，同时前后端也可以拆分部署。

## 后端

后端需要部署到支持长时间运行 FastAPI 应用与流式响应的 Python 平台。

```powershell
cd backend
python -m pip install -e .
python -m uvicorn main:app --app-dir src --host 0.0.0.0 --port 8000
```

在托管平台中按 `backend/.env.example` 配置环境变量。API Key 应放入平台的密钥管理能力，不要写入代码仓库。

## 前端

使用 Vite 构建静态资源：

```powershell
cd frontend
npm ci
npm run build
```

构建前请把 `VITE_API_BASE_URL` 设置为后端公网地址。

## GitHub 仓库展示建议

建议的仓库元数据：

- Description: `全栈 AI 深度研究助手：FastAPI + Vue 3 + SSE + HelloAgents，支持多模型与可插拔搜索后端，适合作为求职作品集项目。`
- Topics: `fastapi`, `vue`, `vite`, `typescript`, `ai-agent`, `deep-research`,
  `llm`, `sse`, `helloagents`, `portfolio`
- Visibility: 求职作品集建议公开；如果仍担心密钥或专有材料误提交，可以先设为私有，检查后再公开。

发布前确认 `backend/.env`、`frontend/.env.local`、`backend/notes/`、`logs/`、`.run/`、`.venv/`、`node_modules/` 和 `__pycache__/` 未被暂存。
