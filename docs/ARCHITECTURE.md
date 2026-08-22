# 架构说明

Deep Research Workbench 由 Vue 前端和 FastAPI 后端组成。前端专注于研究主题输入、实时进度展示、来源查看和报告渲染；后端负责运行配置、模型调用、搜索调度、任务摘要、报告生成和可选的本地笔记持久化。

## 请求流程

1. 用户在 Vue 界面提交研究主题。
2. `POST /research/stream` 创建一次研究任务并返回 SSE 事件流。
3. `PlanningService` 将主题拆解为一组 TODO 任务。
4. 每个任务进入 `dispatch_search`；默认并行聚合 Bing 与 DuckDuckGo，再执行链接规范化、低价值过滤、相关性/权威性排序和域名多样化。
5. `SummarizationService` 基于检索上下文生成任务摘要。
6. `ReportingService` 将已完成任务的摘要整合为最终 Markdown 报告。
7. API 持续把进度、任务状态、来源、摘要片段、工具调用和最终报告推送给浏览器。

## 后端模块

| 文件 | 职责 |
| --- | --- |
| `backend/src/main.py` | FastAPI 应用、请求模型、路由、SSE 响应 |
| `backend/src/config.py` | 环境变量驱动的运行时配置 |
| `backend/src/agent.py` | 端到端研究流程编排 |
| `backend/src/services/planner.py` | 主题到任务列表的规划 |
| `backend/src/services/search.py` | 搜索后端选择、兜底、清洗和来源过滤 |
| `backend/src/services/summarizer.py` | 单个任务的摘要生成 |
| `backend/src/services/reporter.py` | 最终报告合成 |
| `backend/src/services/notes.py` | 本地笔记持久化适配 |
| `backend/src/services/tool_events.py` | 工具调用事件追踪，用于前端流式展示 |

## 前端模块

| 文件 | 职责 |
| --- | --- |
| `frontend/src/App.vue` | 研究表单、任务列表、来源面板、报告视图 |
| `frontend/src/services/api.ts` | API 客户端与 SSE 解析 |
| `frontend/src/style.css` | 全局基础样式 |

## 流式事件

后端可能返回以下事件类型：

- `status`：阶段性进度提示。
- `todo_list`：规划后的研究任务列表。
- `task_status`：任务生命周期变化。
- `sources`：任务级来源载荷。
- `task_summary_chunk`：任务摘要的流式片段。
- `tool_call`：工具调用追踪事件。
- `report_note`：最终报告已写入本地笔记时返回。
- `final_report`：完整 Markdown 报告。
- `done`：流式响应结束。

## 运行边界

- `.env` 文件只在本地使用，并被 git 忽略。
- `backend/notes/`、`logs/`、`.run/`、虚拟环境、依赖缓存和前端构建产物都属于运行时产物。
- 浏览器只访问后端 API，不需要接触模型服务密钥。
