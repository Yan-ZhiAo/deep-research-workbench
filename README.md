# Deep Research Workbench

Deep Research Workbench 是一个面向长问题调研的全栈研究工作台。用户输入一个开放式主题后，系统会自动拆解研究任务，调用可配置搜索源收集资料，对每个任务生成摘要，并汇总成带来源线索的 Markdown 报告。

项目由 Vue 3 前端和 FastAPI 后端组成。前端负责研究输入、任务进度、来源查看和报告渲染；后端负责模型调用、任务规划、搜索调度、摘要生成、报告合成和可选的本地笔记持久化。

## 核心能力

- 任务规划：将开放式研究主题拆解为多个可执行的检索与分析任务。
- 实时进度：通过 SSE 持续返回任务状态、来源、摘要片段、工具日志和最终报告。
- 多模型配置：支持本地模型服务与 OpenAI 兼容接口，可通过环境变量切换。
- 搜索后端：内置 DuckDuckGo/DDGS 与 Bing RSS，并预留 Tavily、Perplexity、SearXNG 扩展入口。
- 报告生成：把任务级摘要和来源线索合成为结构化 Markdown 报告。
- 运行隔离：密钥、日志、依赖缓存、构建产物和本地笔记默认不进入版本库。

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 前端 | Vue 3、TypeScript、Vite |
| 后端 | FastAPI、Pydantic、Uvicorn |
| 模型接口 | OpenAI-compatible client、本地模型服务适配 |
| 搜索能力 | DDGS/DuckDuckGo、Bing RSS，可选 Tavily/Perplexity/SearXNG |
| 实时通信 | Server-Sent Events |
| 工程化 | npm、pyproject.toml、PowerShell 脚本、GitHub Actions |

## 架构概览

```mermaid
flowchart LR
  UI["Vue 研究工作台"] -->|"POST /research/stream"| API["FastAPI API"]
  API --> Planner["任务规划服务"]
  Planner --> Tasks["研究任务列表"]
  Tasks --> Search["搜索调度服务"]
  Search --> Sources["规范化来源"]
  Sources --> Summary["任务摘要服务"]
  Summary --> Report["报告合成服务"]
  API -->|"SSE 事件流"| UI
  Summary -. "可选持久化" .-> Notes["本地笔记"]
  Report -. "可选持久化" .-> Notes
```

详细设计见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)，部署说明见 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)。

## 快速启动

### 后端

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

### 前端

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

### Windows 一键启动

安装前后端依赖后，在项目根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\windows\start-all.ps1
```

停止服务：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\windows\stop-all.ps1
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
| `ENABLE_NOTES` | 是否启用本地笔记持久化 |
| `NOTES_WORKSPACE` | 本地笔记输出目录 |

前端配置位于 `frontend/.env.local`：

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

## API 概览

| 方法 | 路由 | 说明 |
| --- | --- | --- |
| `GET` | `/healthz` | 后端健康检查 |
| `GET` | `/search/backends` | 查询当前可用搜索后端 |
| `POST` | `/research` | 同步研究接口 |
| `POST` | `/research/stream` | 基于 SSE 的流式研究接口 |

## 项目结构

```text
.
|-- backend/                 # FastAPI 应用与研究编排服务
|   |-- src/
|   |   |-- agent.py          # 研究流程编排
|   |   |-- main.py           # API 入口
|   |   |-- services/         # 规划、搜索、摘要、报告、笔记等服务
|   |-- .env.example
|   |-- pyproject.toml
|-- frontend/                # Vue 3 + Vite 前端工作台
|   |-- src/
|   |-- .env.example
|   |-- package.json
|-- docs/                    # 架构、部署与发布文档
|-- scripts/
|   |-- windows/             # Windows 启停脚本
|-- .github/workflows/       # CI 检查
|-- LICENSE
|-- NOTICE.md
```

根目录保留项目入口、许可和文档；运行脚本集中在 `scripts/windows/`；后端、前端、文档和 CI 各自独立，便于维护和部署。

## 本地验证

```powershell
cd backend
.\.venv\Scripts\python.exe -m compileall src

cd ..\frontend
npm run build
```

CI 会在 push 和 pull request 时执行同类检查。

## 许可

项目遵循 Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International 许可。来源与许可说明见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。
