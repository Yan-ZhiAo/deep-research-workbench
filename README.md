# HelloAgents Deep Researcher

面向求职展示的全栈 AI 深度研究助手。项目基于 FastAPI、Vue 3、TypeScript 与 HelloAgents 构建，可以把开放式研究主题拆解为任务计划，调用可配置搜索后端收集资料，通过服务端事件流实时返回进度，并生成带来源线索的 Markdown 研究报告。

本仓库已经按作品集项目进行整理：包含可运行的前后端应用、清晰的分层架构、环境变量模板、Windows 启停脚本、GitHub Actions CI 与部署说明，适合用于简历、面试讲解和技术能力展示。

## 项目定位

这个项目不是简单的 Chat 页面，而是一个围绕「研究任务编排」设计的 AI Agent 应用。它重点展示以下能力：

- 将用户输入的研究主题拆解为多步任务，并按任务执行检索、摘要和报告生成。
- 前端通过 SSE 实时展示任务状态、检索来源、摘要片段、工具调用日志和最终报告。
- 后端支持 Ollama、LM Studio 以及 OpenAI 兼容接口，可接入 DeepSeek 等托管模型。
- 搜索层内置 DuckDuckGo/DDGS 与 Bing RSS 兜底方案，并预留 Tavily、Perplexity、SearXNG 等扩展。
- 可选接入 HelloAgents NoteTool，把中间摘要和最终报告落到本地笔记目录，便于追踪过程。
- 对密钥、日志、依赖缓存、运行产物和本地笔记做了版本控制隔离，便于公开发布。

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 前端 | Vue 3、TypeScript、Vite |
| 后端 | FastAPI、Pydantic、Uvicorn |
| Agent 编排 | HelloAgents、OpenAI-compatible model client |
| 搜索能力 | DDGS/DuckDuckGo、Bing RSS，可选 Tavily/Perplexity/SearXNG |
| 实时通信 | Server-Sent Events |
| 工程化 | npm、pyproject.toml、PowerShell 脚本、GitHub Actions |

## 架构设计

浏览器把研究主题提交给 FastAPI 后端。后端规划器先拆解研究任务，搜索服务负责获取并规范化来源，摘要服务逐项压缩信息，报告服务再合成为最终 Markdown 报告。前端通过 SSE 持续接收事件并更新页面状态。

```mermaid
flowchart LR
  UI["Vue 研究工作台"] -->|"POST /research/stream"| API["FastAPI API"]
  API --> Planner["PlanningService"]
  Planner --> Tasks["研究任务列表"]
  Tasks --> Search["搜索调度"]
  Search --> Sources["规范化来源"]
  Sources --> Summary["SummarizationService"]
  Summary --> Report["ReportingService"]
  API -->|"SSE 事件流"| UI
  Summary -. "可选持久化" .-> Notes["HelloAgents NoteTool"]
  Report -. "可选持久化" .-> Notes
```

更多架构细节见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)，发布步骤见 [docs/PUBLISHING.md](docs/PUBLISHING.md)。

## 快速启动

### 1. 后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e .
Copy-Item .env.example .env
```

编辑 `backend/.env`，填入模型与搜索配置：

```dotenv
LLM_PROVIDER=custom
LLM_MODEL_ID=deepseek-v4-flash
LLM_API_KEY=your-provider-api-key
LLM_BASE_URL=https://api.deepseek.com
SEARCH_API=duckduckgo
```

启动后端：

```powershell
.\.venv\Scripts\python.exe src\main.py
```

健康检查地址：

```text
http://localhost:8000/healthz
```

### 2. 前端

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev -- --host 127.0.0.1 --port 5174
```

访问：

```text
http://127.0.0.1:5174
```

### 3. Windows 一键启动

安装前后端依赖后，可以在项目根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\start-all.ps1
```

停止服务：

```powershell
powershell -ExecutionPolicy Bypass -File .\stop-all.ps1
```

## 配置说明

后端配置位于 `backend/.env`：

| 变量 | 用途 |
| --- | --- |
| `LLM_PROVIDER` | 模型提供方，支持 `ollama`、`lmstudio`、`custom` |
| `LLM_MODEL_ID` | 发送给模型客户端的模型名称 |
| `LLM_API_KEY` | 托管模型服务的 API Key |
| `LLM_BASE_URL` | OpenAI 兼容接口地址 |
| `SEARCH_API` | 搜索后端，支持 `duckduckgo`、`bing`、`tavily`、`perplexity`、`searxng` |
| `MAX_WEB_RESEARCH_LOOPS` | 单次研究最多执行的任务数量 |
| `ENABLE_NOTES` | 是否启用 NoteTool 本地持久化 |
| `NOTES_WORKSPACE` | 本地笔记输出目录 |

前端配置位于 `frontend/.env.local`：

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

## API 概览

| 方法 | 路由 | 说明 |
| --- | --- | --- |
| `GET` | `/healthz` | 后端健康检查 |
| `GET` | `/search/backends` | 查询当前搜索后端选项 |
| `POST` | `/research` | 同步研究接口 |
| `POST` | `/research/stream` | 基于 SSE 的流式研究接口 |

## 仓库结构

```text
.
|-- backend/                 # FastAPI 应用与 Agent 服务
|   |-- src/
|   |   |-- agent.py          # 研究流程编排
|   |   |-- main.py           # API 入口
|   |   |-- services/         # 规划、搜索、摘要、报告等服务
|   |-- .env.example
|   |-- pyproject.toml
|-- frontend/                # Vue 3 + Vite 前端
|   |-- src/
|   |-- .env.example
|   |-- package.json
|-- docs/                    # 架构、部署与发布文档
|-- .github/workflows/       # CI 检查
|-- start-all.ps1            # Windows 本地启动脚本
|-- stop-all.ps1
```

## 本地验证

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall src

cd ..\frontend
npm run build
```

CI 会在 push 和 pull request 时执行同类检查。

## 求职展示亮点

- 全栈工程能力：从 Vue 实时交互到 FastAPI 服务编排都有完整实现。
- AI Agent 落地能力：把规划、检索、摘要、报告生成拆成清晰的服务边界。
- 流式用户体验：使用 SSE 呈现长任务进度，避免等待式黑盒体验。
- 可扩展设计：模型提供方与搜索后端均可替换，适合演示工程扩展性。
- 安全发布意识：密钥、运行日志、缓存与本地笔记不会进入版本库。
- 文档与 CI：提供架构文档、部署说明、启动脚本和自动化检查，便于协作与面试复现。

## 简历表述参考

```text
开发并整理一个全栈 AI 深度研究助手，使用 Vue 3 + TypeScript 构建实时研究工作台，
使用 FastAPI + HelloAgents 实现任务规划、网页检索、摘要生成和 Markdown 报告合成。
项目支持 SSE 流式进度反馈、多模型提供方配置、可插拔搜索后端、环境变量隔离、
Windows 一键启动脚本和 GitHub Actions CI，可作为 AI Agent 工程化落地案例展示。
```

## 来源与许可

本项目基于 Datawhale Hello-Agents 深度研究参考案例进行工程化整理与扩展，保留原始材料的许可要求与来源说明。项目遵循 Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International 许可，详见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。
