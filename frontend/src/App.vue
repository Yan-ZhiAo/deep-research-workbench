<template>
  <div class="app-shell">
    <header v-if="!isExpanded" class="site-header">
      <a class="brand" href="#" aria-label="深度研究首页" @click.prevent>
        <span class="brand-mark"><ResearchMark /></span>
        <span>深度研究</span>
      </a>
      <span class="header-note">Evidence-first research</span>
    </header>

    <main v-if="!isExpanded" class="landing">
      <section class="hero" aria-labelledby="hero-title">
        <span class="eyebrow">AI research, grounded in sources</span>
        <h1 id="hero-title">深度研究工作台</h1>
        <p>把一个复杂问题，变成可追溯、可核验、可直接交付的研究报告。</p>
        <div class="hero-proof" aria-label="产品能力">
          <span>多源交叉检索</span><i></i><span>实时研究进度</span><i></i><span>证据可回溯</span>
        </div>
      </section>

      <form class="research-card" @submit.prevent="handleSubmit">
        <div class="field-head">
          <label for="research-topic">你想研究什么？</label>
          <span>{{ form.topic.length }} / 500</span>
        </div>
        <textarea
          id="research-topic"
          v-model="form.topic"
          maxlength="500"
          rows="5"
          required
          autofocus
          placeholder="描述一个具体问题，例如：分析 AI 智能体在企业流程中的应用、成本与风险"
          @keydown.ctrl.enter.prevent="handleSubmit"
          @keydown.meta.enter.prevent="handleSubmit"
        ></textarea>

        <div class="example-row" aria-label="示例研究主题">
          <span>试试：</span>
          <button
            v-for="example in exampleTopics"
            :key="example"
            type="button"
            class="example-chip"
            @click="form.topic = example"
          >
            {{ example }}
          </button>
        </div>

        <div class="form-footer">
          <label class="engine-picker" for="search-engine">
            <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <circle cx="11" cy="11" r="6.5" stroke="currentColor" stroke-width="1.8" />
              <path d="m16 16 4 4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
            </svg>
            <span>
              <small>搜索引擎</small>
              <select id="search-engine" v-model="form.searchApi" :disabled="searchBackendsLoading">
                <option v-for="option in searchOptions" :key="option.value" :value="option.value">
                  {{ option.label }}
                </option>
              </select>
            </span>
          </label>
          <button class="primary-button" type="submit" :disabled="loading">
            <span>{{ loading ? "正在启动" : "开始深度研究" }}</span>
            <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M5 12h13m-5-5 5 5-5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
        </div>

        <p v-if="error" class="form-note error" role="alert">{{ error }}</p>
        <p v-else class="form-hint">按 Ctrl / ⌘ + Enter 快速开始 · 主题越具体，结果越准确</p>
      </form>

    </main>

    <div v-else class="workspace">
      <aside class="workspace-rail">
        <div class="rail-brand">
          <span class="brand-mark"><ResearchMark /></span>
          <div>
            <strong>深度研究</strong>
            <span>Research workspace</span>
          </div>
        </div>

        <section class="topic-card">
          <span class="section-kicker">当前主题</span>
          <h2>{{ form.topic }}</h2>
          <span class="source-badge">{{ selectedSearchLabel }}</span>
        </section>

        <section class="progress-card">
          <div class="progress-head">
            <span>整体进度</span>
            <strong>{{ progressPercent }}%</strong>
          </div>
          <div
            class="progress-track"
            role="progressbar"
            aria-label="研究进度"
            :aria-valuenow="progressPercent"
            aria-valuemin="0"
            aria-valuemax="100"
          >
            <span :style="{ width: `${progressPercent}%` }"></span>
          </div>
          <p>{{ completedTasks }} / {{ totalTasks || 1 }} 个任务已结束</p>
        </section>

        <nav v-if="todoTasks.length" class="task-nav" aria-label="研究任务">
          <span class="section-kicker">研究任务</span>
          <button
            v-for="task in todoTasks"
            :key="task.id"
            type="button"
            :class="['task-nav-item', { active: task.id === activeTaskId }]"
            @click="activeTaskId = task.id"
          >
            <span class="task-index">{{ String(task.id).padStart(2, "0") }}</span>
            <span class="task-nav-copy">
              <strong>{{ task.title }}</strong>
              <small>{{ formatTaskStatus(task.status) }}</small>
            </span>
            <span :class="['status-dot', task.status]" aria-hidden="true"></span>
          </button>
        </nav>

        <div class="rail-actions">
          <button type="button" class="ghost-button" :disabled="loading" @click="goBack">
            修改主题
          </button>
          <button type="button" class="ghost-button" @click="startNewResearch">
            新建研究
          </button>
        </div>
      </aside>

      <main class="work-area">
        <header class="work-header">
          <div>
            <span :class="['live-indicator', { active: loading }]">
              <i></i>{{ loading ? "研究进行中" : error ? "流程中断" : "研究已完成" }}
            </span>
            <p>{{ statusDescription }}</p>
          </div>
          <span v-if="loading || elapsedSeconds" class="elapsed-time">{{ formattedElapsed }}</span>
          <button
            v-if="loading"
            type="button"
            class="danger-button"
            @click="cancelResearch"
          >
            停止研究
          </button>
        </header>

        <div v-if="error" class="alert-banner" role="alert">
          <div><strong>研究未能完成</strong><span>{{ error }}</span></div>
          <button type="button" class="ghost-button" @click="handleSubmit">重试</button>
        </div>

        <details v-if="progressLogs.length" class="activity-panel" :open="!loading">
          <summary>
            <span>流程记录</span>
            <small>{{ progressLogs.length }} 条更新</small>
          </summary>
          <ol>
            <li v-for="(log, index) in progressLogs" :key="`${index}-${log}`">
              <span>{{ index + 1 }}</span>
              <p>{{ cleanDisplayText(log) }}</p>
            </li>
          </ol>
        </details>

        <section v-if="!todoTasks.length && loading" class="loading-state" aria-live="polite">
          <span class="loader" aria-hidden="true"></span>
          <h2>正在拆解研究问题</h2>
          <p>系统正在规划任务与检索方向，请稍候。</p>
        </section>

        <article v-if="currentTask" class="content-card task-detail-card">
          <header class="content-card-header">
            <div>
              <span class="section-kicker">任务 {{ currentTask.id }}</span>
              <h2>{{ currentTaskTitle }}</h2>
              <p>{{ currentTaskIntent }}</p>
            </div>
            <span :class="['status-pill', currentTask.status]">
              {{ formatTaskStatus(currentTask.status) }}
            </span>
          </header>

          <div class="query-line">
            <span>检索词</span>
            <code>{{ currentTaskQuery }}</code>
          </div>

          <section v-if="currentTask.notices.length" class="notice-list">
            <h3>任务动态</h3>
            <ul>
              <li v-for="(notice, index) in currentTask.notices" :key="`${index}-${notice}`">
                {{ cleanDisplayText(notice) }}
              </li>
            </ul>
          </section>

          <div class="task-grid">
            <section class="sub-card sources-card">
              <div class="sub-card-head">
                <h3>参考来源</h3>
                <span>{{ currentTaskSources.length }}</span>
              </div>
              <ul v-if="currentTaskSources.length" class="source-list">
                <li v-for="(source, index) in currentTaskSources" :key="`${index}-${source.url}`">
                  <div class="source-meta">
                    <span>{{ source.domain || getSourceDomain(source.url) }}</span>
                    <span :class="['quality-badge', { authority: source.quality === '权威来源' }]">{{ source.quality }}</span>
                  </div>
                  <a
                    v-if="source.url"
                    :href="source.url"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    <span>{{ source.title || `来源 ${index + 1}` }}</span>
                    <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                      <path d="M9 7h8v8M17 7 7 17" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
                    </svg>
                  </a>
                  <strong v-else>{{ source.title || `来源 ${index + 1}` }}</strong>
                  <p v-if="source.snippet || source.raw">
                    {{ source.snippet || source.raw }}
                  </p>
                </li>
              </ul>
              <p v-else class="empty-copy">尚未获取到有效来源。</p>
            </section>

            <section class="sub-card summary-card">
              <div class="sub-card-head">
                <h3>任务总结</h3>
                <span v-if="currentTask.status === 'in_progress'" class="typing-dot">生成中</span>
              </div>
              <div
                v-if="currentTaskSummary"
                class="markdown-body compact"
                v-html="renderMarkdown(currentTaskSummary)"
              ></div>
              <p v-else class="empty-copy">总结将在检索完成后生成。</p>
            </section>
          </div>

          <details v-if="currentTaskToolCalls.length" class="tool-panel">
            <summary>工具调用详情（{{ currentTaskToolCalls.length }}）</summary>
            <div class="tool-list">
              <article
                v-for="entry in currentTaskToolCalls"
                :key="`${entry.eventId}-${entry.timestamp}`"
              >
                <header>
                  <strong>{{ entry.agent }} → {{ entry.tool }}</strong>
                  <span>#{{ entry.eventId }}</span>
                </header>
                <pre>{{ formatToolParameters(entry) }}</pre>
                <pre v-if="entry.result">{{ formatToolResult(entry.result) }}</pre>
              </article>
            </div>
          </details>
        </article>

        <article v-if="reportMarkdown" class="content-card report-card">
          <header class="report-header">
            <div>
              <span class="section-kicker">最终交付</span>
              <h2>研究报告</h2>
              <p>报告中的参考来源可直接打开核验。</p>
            </div>
            <div class="report-actions">
              <div class="view-switch" aria-label="报告显示模式">
                <button
                  type="button"
                  :class="{ active: reportView === 'preview' }"
                  @click="reportView = 'preview'"
                >
                  预览
                </button>
                <button
                  type="button"
                  :class="{ active: reportView === 'source' }"
                  @click="reportView = 'source'"
                >
                  Markdown
                </button>
              </div>
              <button type="button" class="icon-button" aria-label="复制 Markdown" title="复制 Markdown" @click="copyReport">
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <rect x="8" y="8" width="11" height="11" rx="2" stroke="currentColor" stroke-width="1.7" />
                  <path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2" stroke="currentColor" stroke-width="1.7" />
                </svg>
              </button>
              <button type="button" class="icon-button dark" aria-label="下载 Markdown" title="下载 Markdown" @click="downloadReport">
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M12 4v11m0 0 4-4m-4 4-4-4M5 19h14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </button>
            </div>
          </header>
          <div
            v-if="reportView === 'preview'"
            class="markdown-body report-markdown"
            v-html="renderMarkdown(reportMarkdown)"
          ></div>
          <pre v-else class="markdown-source"><code>{{ normalizedReport }}</code></pre>
        </article>
      </main>
    </div>

    <transition name="toast">
      <div v-if="actionMessage" class="toast" role="status">{{ actionMessage }}</div>
    </transition>
  </div>
</template>

<script lang="ts" setup>
import DOMPurify from "dompurify";
import MarkdownIt from "markdown-it";
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";

import ResearchMark from "./components/ResearchMark.vue";

import {
  fetchSearchBackends,
  runResearchStream,
  type ResearchStreamEvent,
  type SearchBackendOption
} from "./services/api";

interface SourceItem {
  title: string;
  url: string;
  snippet: string;
  raw: string;
  domain: string;
  quality: string;
  relevanceScore: number;
}

interface ToolCallLog {
  eventId: number;
  agent: string;
  tool: string;
  parameters: Record<string, unknown>;
  result: string;
  noteId: string | null;
  notePath: string | null;
  timestamp: number;
}

interface TodoTaskView {
  id: number;
  title: string;
  intent: string;
  query: string;
  status: string;
  summary: string;
  sourcesSummary: string;
  sourceItems: SourceItem[];
  notices: string[];
  noteId: string | null;
  notePath: string | null;
  toolCalls: ToolCallLog[];
}

const markdown = new MarkdownIt({
  breaks: true,
  html: false,
  linkify: true,
  typographer: true
});

markdown.renderer.rules.link_open = (tokens, index, options, env, self) => {
  tokens[index].attrSet("target", "_blank");
  tokens[index].attrSet("rel", "noopener noreferrer");
  return self.renderToken(tokens, index, options);
};

const exampleTopics = [
  "AI 智能体与企业数字员工",
  "具身智能与人形机器人商业化",
  "端侧 AI 与智能眼镜"
];

const form = reactive({ topic: "", searchApi: "hybrid" });
const loading = ref(false);
const error = ref("");
const isExpanded = ref(false);
const progressLogs = ref<string[]>([]);
const todoTasks = ref<TodoTaskView[]>([]);
const activeTaskId = ref<number | null>(null);
const reportMarkdown = ref("");
const reportView = ref<"preview" | "source">("preview");
const actionMessage = ref("");
const searchBackendsLoading = ref(true);
const searchOptions = ref<SearchBackendOption[]>([
  { value: "hybrid", label: "智能聚合搜索" },
  { value: "bing", label: "Bing" },
  { value: "duckduckgo", label: "DuckDuckGo" }
]);

let currentController: AbortController | null = null;
let toastTimer: number | null = null;
let elapsedTimer: number | null = null;
const elapsedSeconds = ref(0);
const DRAFT_KEY = "deep-research-topic-draft";

const TASK_STATUS_LABEL: Record<string, string> = {
  pending: "等待中",
  in_progress: "研究中",
  completed: "已完成",
  skipped: "已跳过",
  failed: "失败",
  cancelled: "已取消"
};

const terminalStatuses = new Set(["completed", "skipped", "failed", "cancelled"]);

const totalTasks = computed(() => todoTasks.value.length);
const completedTasks = computed(
  () => todoTasks.value.filter((task) => terminalStatuses.has(task.status)).length
);
const progressPercent = computed(() => {
  if (!totalTasks.value) return loading.value ? 8 : 0;
  return Math.round((completedTasks.value / totalTasks.value) * 100);
});
const currentTask = computed(() => {
  if (activeTaskId.value !== null) {
    return todoTasks.value.find((task) => task.id === activeTaskId.value) ?? null;
  }
  return todoTasks.value[0] ?? null;
});
const currentTaskTitle = computed(() => currentTask.value?.title ?? "");
const currentTaskIntent = computed(() => currentTask.value?.intent ?? "");
const currentTaskQuery = computed(() => currentTask.value?.query ?? "");
const currentTaskSummary = computed(() => currentTask.value?.summary ?? "");
const currentTaskSources = computed(() => currentTask.value?.sourceItems ?? []);
const currentTaskToolCalls = computed(() => currentTask.value?.toolCalls ?? []);
const selectedSearchLabel = computed(
  () => searchOptions.value.find((option) => option.value === form.searchApi)?.label ?? "智能聚合搜索"
);
const formattedElapsed = computed(() => {
  const minutes = Math.floor(elapsedSeconds.value / 60);
  const seconds = elapsedSeconds.value % 60;
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
});
const normalizedReport = computed(() => normalizeMarkdown(reportMarkdown.value));
const statusDescription = computed(() => {
  if (error.value) return "已保留当前任务进度，你可以返回修改主题后重试。";
  if (loading.value) {
    return todoTasks.value.length
      ? `正在处理 ${totalTasks.value} 个研究任务，结果会实时更新。`
      : "正在分析主题并创建研究计划。";
  }
  return reportMarkdown.value ? "报告已生成，可预览、复制或下载。" : "研究流程已停止。";
});

function formatTaskStatus(status: string): string {
  return TASK_STATUS_LABEL[status] ?? status;
}

function cleanDisplayText(value: string): string {
  return value
    .replace(/^\s*[*+-]\s+/gm, "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*\n]+)\*/g, "$1")
    .trim();
}

function stripToolCalls(value: string): string {
  const marker = "[TOOL_CALL:";
  const parts: string[] = [];
  let cursor = 0;

  while (cursor < value.length) {
    const start = value.indexOf(marker, cursor);
    if (start === -1) {
      parts.push(value.slice(cursor));
      break;
    }
    parts.push(value.slice(cursor, start));
    let depth = 1;
    let quote = "";
    let escaped = false;
    let index = start + 1;
    for (; index < value.length; index += 1) {
      const char = value[index];
      if (quote) {
        if (escaped) escaped = false;
        else if (char === "\\") escaped = true;
        else if (char === quote) quote = "";
      } else if (char === '"' || char === "'") quote = char;
      else if (char === "[") depth += 1;
      else if (char === "]") {
        depth -= 1;
        if (depth === 0) {
          index += 1;
          break;
        }
      }
    }
    cursor = index;
  }
  return parts.join("");
}

function normalizeMarkdown(value: string): string {
  return stripToolCalls(value)
    .replace(/\r\n/g, "\n")
    .replace(/^\s*```(?:markdown|md)?\s*\n?/i, "")
    .replace(/\n?```\s*$/i, "")
    .trim();
}

function renderMarkdown(value: string): string {
  return DOMPurify.sanitize(markdown.render(normalizeMarkdown(value)), {
    ADD_ATTR: ["target"]
  });
}

function showToast(message: string): void {
  actionMessage.value = message;
  if (toastTimer !== null) window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => {
    actionMessage.value = "";
    toastTimer = null;
  }, 2200);
}

function addProgressLog(message: string): void {
  const cleaned = message.trim();
  if (!cleaned || progressLogs.value.at(-1) === cleaned) return;
  progressLogs.value.push(cleaned);
  if (progressLogs.value.length > 120) progressLogs.value.splice(0, 20);
}

function safeUrl(value: string): string {
  try {
    const parsed = new URL(value);
    return parsed.protocol === "http:" || parsed.protocol === "https:" ? parsed.href : "";
  } catch {
    return "";
  }
}

function getSourceDomain(value: string): string {
  try {
    return new URL(value).hostname.replace(/^www\./, "");
  } catch {
    return "网页来源";
  }
}

function parseStructuredSources(value: unknown): SourceItem[] {
  if (!Array.isArray(value)) return [];
  return value.flatMap((entry) => {
    const item = ensureRecord(entry);
    const url = safeUrl(typeof item.url === "string" ? item.url : "");
    if (!url) return [];
    const snippet = typeof item.snippet === "string" ? item.snippet.trim() : "";
    return [{
      title: typeof item.title === "string" ? item.title.trim() : url,
      url,
      snippet: snippet.length > 360 ? `${snippet.slice(0, 360)}…` : snippet,
      raw: "",
      domain: typeof item.domain === "string" ? item.domain : getSourceDomain(url),
      quality: typeof item.quality === "string" ? item.quality : "相关来源",
      relevanceScore: typeof item.relevance_score === "number" ? item.relevance_score : 0
    }];
  });
}

function parseSources(raw: string): SourceItem[] {
  if (!raw) return [];
  const items: SourceItem[] = [];
  let current: SourceItem | null = null;
  const truncate = (value: string, max = 360) => {
    const text = value.trim();
    return text.length > max ? `${text.slice(0, max)}…` : text;
  };
  const flush = () => {
    if (!current) return;
    current.url = safeUrl(current.url);
    current.snippet = truncate(current.snippet);
    current.raw = truncate(current.raw, 420);
    if (current.title || current.url || current.snippet || current.raw) {
      if (!current.title) current.title = current.url;
      items.push(current);
    }
    current = null;
  };
  const ensureCurrent = () => {
    if (!current) current = { title: "", url: "", snippet: "", raw: "", domain: "", quality: "相关来源", relevanceScore: 0 };
    return current;
  };

  for (const rawLine of raw.split("\n")) {
    const line = rawLine.trim();
    if (!line) continue;
    const inlineSource = line.match(/^(?:[*•-]\s*)?(.+?)\s*:\s*(https?:\/\/\S+)$/i);
    if (inlineSource) {
      flush();
      current = { title: inlineSource[1].trim(), url: inlineSource[2], snippet: "", raw: "", domain: getSourceDomain(inlineSource[2]), quality: "相关来源", relevanceScore: 0 };
      continue;
    }
    const sourceTitle = line.match(/^(?:Source|信息来源)\s*:\s*(.+)$/i);
    if (sourceTitle) {
      flush();
      current = { title: sourceTitle[1].trim(), url: "", snippet: "", raw: "", domain: "", quality: "相关来源", relevanceScore: 0 };
      continue;
    }
    const url = line.match(/^URL\s*:\s*(.+)$/i);
    if (url) {
      ensureCurrent().url = url[1].trim();
      continue;
    }
    const snippet = line.match(/^(?:Most relevant content from source|信息内容)\s*:\s*(.+)$/i);
    if (snippet) {
      ensureCurrent().snippet = snippet[1].trim();
      continue;
    }
    const rawContent = line.match(/^(?:Full source content limited to|信息内容限制为)\s*:\s*(.+)$/i);
    if (rawContent) {
      ensureCurrent().raw = rawContent[1].trim();
      continue;
    }
    if (/^https?:\/\//i.test(line) && !ensureCurrent().url) {
      ensureCurrent().url = line;
      continue;
    }
    const item = ensureCurrent();
    item.raw = item.raw ? `${item.raw}\n${line}` : line;
  }
  flush();
  return items;
}

function extractOptionalString(value: unknown): string | null {
  return typeof value === "string" && value.trim() ? value.trim() : null;
}

function ensureRecord(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : {};
}

function applyNoteMetadata(task: TodoTaskView, payload: Record<string, unknown>): void {
  task.noteId = extractOptionalString(payload.note_id) ?? task.noteId;
  task.notePath = extractOptionalString(payload.note_path) ?? task.notePath;
}

function formatToolParameters(entry: ToolCallLog): string {
  const entries = Object.entries(entry.parameters);
  if (!entries.length) return "无参数";
  return entries
    .map(([key, value]) => {
      const formatted =
        typeof value === "string"
          ? value
          : JSON.stringify(value, null, 2) ?? String(value);
      return `${key}：${formatted}`;
    })
    .join("\n");
}

function formatToolResult(result: string): string {
  const text = result.trim();
  return text.length > 1200 ? `${text.slice(0, 1200)}…` : text;
}

function findTask(taskId: unknown): TodoTaskView | undefined {
  const id = typeof taskId === "number" ? taskId : Number(taskId);
  return Number.isFinite(id) ? todoTasks.value.find((task) => task.id === id) : undefined;
}

function upsertTaskMetadata(task: TodoTaskView, payload: Record<string, unknown>): void {
  if (typeof payload.title === "string" && payload.title.trim()) task.title = payload.title.trim();
  if (typeof payload.intent === "string" && payload.intent.trim()) task.intent = payload.intent.trim();
  if (typeof payload.query === "string" && payload.query.trim()) task.query = payload.query.trim();
}

function resetWorkflowState(): void {
  todoTasks.value = [];
  activeTaskId.value = null;
  reportMarkdown.value = "";
  progressLogs.value = [];
  reportView.value = "preview";
  error.value = "";
}

async function loadSearchBackends(): Promise<void> {
  searchBackendsLoading.value = true;
  try {
    const data = await fetchSearchBackends();
    const available = new Map(
      (Array.isArray(data.options) ? data.options : []).map((option) => [option.value, option])
    );
    searchOptions.value = Array.from(available.values());
    form.searchApi = available.has("hybrid")
      ? "hybrid"
      : available.has(data.default)
        ? data.default
        : searchOptions.value[0]?.value ?? "bing";
  } catch {
    searchOptions.value = [
      { value: "hybrid", label: "智能聚合搜索" },
      { value: "bing", label: "Bing" },
      { value: "duckduckgo", label: "DuckDuckGo" }
    ];
  } finally {
    searchBackendsLoading.value = false;
  }
}

function handleStreamEvent(event: ResearchStreamEvent): void {
  const payload = event as Record<string, unknown>;
  if (event.type === "status") {
    const message = typeof event.message === "string" ? event.message.trim() : "流程状态更新";
    addProgressLog(message);
    const task = findTask(payload.task_id);
    if (task && message && task.notices.at(-1) !== message) {
      task.notices.push(message);
      applyNoteMetadata(task, payload);
    }
    return;
  }

  if (event.type === "todo_list") {
    const tasks = Array.isArray(event.tasks) ? (event.tasks as Record<string, unknown>[]) : [];
    todoTasks.value = tasks.map((item, index) => {
      const candidate = typeof item.id === "number" ? item.id : Number(item.id);
      const id = Number.isFinite(candidate) ? candidate : index + 1;
      return {
        id,
        title: typeof item.title === "string" && item.title.trim() ? item.title.trim() : `任务 ${id}`,
        intent:
          typeof item.intent === "string" && item.intent.trim()
            ? item.intent.trim()
            : "探索与主题相关的关键信息",
        query:
          typeof item.query === "string" && item.query.trim() ? item.query.trim() : form.topic.trim(),
        status:
          typeof item.status === "string" && item.status.trim() ? item.status.trim() : "pending",
        summary: "",
        sourcesSummary: "",
        sourceItems: [],
        notices: [],
        noteId: extractOptionalString(item.note_id),
        notePath: extractOptionalString(item.note_path),
        toolCalls: []
      };
    });
    activeTaskId.value = todoTasks.value[0]?.id ?? null;
    addProgressLog(todoTasks.value.length ? "研究任务已规划完成" : "使用默认任务继续研究");
    return;
  }

  if (event.type === "task_status") {
    const task = findTask(payload.task_id);
    if (!task) return;
    upsertTaskMetadata(task, payload);
    applyNoteMetadata(task, payload);
    const status = typeof payload.status === "string" ? payload.status : task.status;
    task.status = status;
    if (status === "in_progress") {
      task.summary = "";
      task.sourcesSummary = "";
      task.sourceItems = [];
      task.notices = [];
      if (activeTaskId.value === null) activeTaskId.value = task.id;
      addProgressLog(`开始研究：${task.title}`);
    } else {
      if (typeof payload.summary === "string" && payload.summary.trim()) {
        task.summary = payload.summary.trim();
      }
      if (typeof payload.sources_summary === "string" && payload.sources_summary.trim()) {
        task.sourcesSummary = payload.sources_summary.trim();
        task.sourceItems = parseSources(task.sourcesSummary);
      }
      addProgressLog(`${formatTaskStatus(status)}：${task.title}`);
    }
    return;
  }

  if (event.type === "sources") {
    const task = findTask(payload.task_id);
    if (!task) return;
    const latest = [payload.latest_sources, payload.sources_summary, payload.raw_context]
      .find((value) => typeof value === "string" && value.trim());
    const structuredSources = parseStructuredSources(payload.source_items);
    if (structuredSources.length) {
      task.sourceItems = structuredSources;
      task.sourcesSummary = typeof latest === "string" ? latest.trim() : "";
      addProgressLog(`已筛选 ${structuredSources.length} 个有效来源：${task.title}`);
    } else if (typeof latest === "string") {
      task.sourcesSummary = latest.trim();
      task.sourceItems = parseSources(task.sourcesSummary);
      addProgressLog(`已更新来源：${task.title}`);
    }
    applyNoteMetadata(task, payload);
    return;
  }

  if (event.type === "task_summary_chunk") {
    const task = findTask(payload.task_id);
    if (!task) return;
    if (typeof payload.content === "string") task.summary += payload.content;
    applyNoteMetadata(task, payload);
    return;
  }

  if (event.type === "tool_call") {
    const task = findTask(payload.task_id);
    const agent = typeof payload.agent === "string" ? payload.agent : "Agent";
    const tool = typeof payload.tool === "string" ? payload.tool : "tool";
    if (task) {
      const noteId = extractOptionalString(payload.note_id);
      const notePath = extractOptionalString(payload.note_path);
      task.toolCalls.push({
        eventId: typeof payload.event_id === "number" ? payload.event_id : Date.now(),
        agent,
        tool,
        parameters: ensureRecord(payload.parameters),
        result: typeof payload.result === "string" ? payload.result : "",
        noteId,
        notePath,
        timestamp: Date.now()
      });
      task.noteId = noteId ?? task.noteId;
      task.notePath = notePath ?? task.notePath;
      addProgressLog(`${agent} 调用了 ${tool}（任务 ${task.id}）`);
    }
    return;
  }

  if (event.type === "final_report") {
    reportMarkdown.value = typeof payload.report === "string" ? payload.report.trim() : "";
    if (reportMarkdown.value) addProgressLog("Markdown 报告已生成");
    return;
  }

  if (event.type === "error") {
    error.value =
      typeof payload.detail === "string" && payload.detail.trim()
        ? payload.detail.trim()
        : "研究过程中发生错误，请稍后重试。";
    addProgressLog("研究流程已中断");
  }
}

async function handleSubmit(): Promise<void> {
  const topic = form.topic.trim();
  if (topic.length < 2) {
    error.value = "请输入至少 2 个字符的研究主题。";
    return;
  }
  currentController?.abort();
  resetWorkflowState();
  loading.value = true;
  elapsedSeconds.value = 0;
  if (elapsedTimer !== null) window.clearInterval(elapsedTimer);
  elapsedTimer = window.setInterval(() => { elapsedSeconds.value += 1; }, 1000);
  isExpanded.value = true;
  const controller = new AbortController();
  currentController = controller;

  try {
    await runResearchStream(
      {
        topic,
        search_api: form.searchApi
      },
      handleStreamEvent,
      { signal: controller.signal }
    );
    if (!reportMarkdown.value && !error.value && !controller.signal.aborted) {
      error.value = "研究流程已结束，但没有生成有效报告，请重试。";
    }
  } catch (caught) {
    if (caught instanceof DOMException && caught.name === "AbortError") {
      todoTasks.value.forEach((task) => {
        if (task.status === "in_progress") task.status = "cancelled";
      });
      addProgressLog("已取消当前研究");
    } else {
      error.value = caught instanceof Error ? caught.message : "请求失败，请检查后端服务。";
    }
  } finally {
    loading.value = false;
    if (elapsedTimer !== null) {
      window.clearInterval(elapsedTimer);
      elapsedTimer = null;
    }
    if (currentController === controller) currentController = null;
  }
}

function cancelResearch(): void {
  if (loading.value && currentController) currentController.abort();
}

function goBack(): void {
  if (!loading.value) isExpanded.value = false;
}

function startNewResearch(): void {
  currentController?.abort();
  currentController = null;
  loading.value = false;
  resetWorkflowState();
  form.topic = "";
  isExpanded.value = false;
}

async function copyReport(): Promise<void> {
  try {
    await navigator.clipboard.writeText(normalizedReport.value);
    showToast("Markdown 已复制");
  } catch {
    window.prompt("复制以下 Markdown", normalizedReport.value);
  }
}

function downloadReport(): void {
  const blob = new Blob([`${normalizedReport.value}\n`], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  const date = new Date().toISOString().slice(0, 10);
  anchor.href = url;
  anchor.download = `deep-research-${date}.md`;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
  showToast("Markdown 报告已下载");
}

onMounted(() => {
  form.topic = window.localStorage.getItem(DRAFT_KEY) ?? "";
  void loadSearchBackends();
});
watch(() => form.topic, (topic) => {
  if (topic.trim()) window.localStorage.setItem(DRAFT_KEY, topic);
  else window.localStorage.removeItem(DRAFT_KEY);
});
onBeforeUnmount(() => {
  currentController?.abort();
  if (toastTimer !== null) window.clearTimeout(toastTimer);
  if (elapsedTimer !== null) window.clearInterval(elapsedTimer);
});
</script>

<style scoped>
:global(*) { box-sizing: border-box; }
:global(body) { background: #f5f5f3; color: #151515; }
:global(button), :global(textarea), :global(select) { font: inherit; }
:global(button), :global(a), :global(select) { -webkit-tap-highlight-color: transparent; }

.app-shell {
  --ink: #151515;
  --muted: #686868;
  --line: #dededb;
  --soft: #f1f1ef;
  --paper: #ffffff;
  --green: #151515;
  --green-dark: #000000;
  min-height: 100vh;
  background-color: #f5f5f3;
  background-image:
    radial-gradient(circle at 50% 4%, rgba(255, 255, 255, 0.96), transparent 34%),
    linear-gradient(rgba(21, 21, 21, 0.025) 1px, transparent 1px),
    linear-gradient(90deg, rgba(21, 21, 21, 0.025) 1px, transparent 1px);
  background-size: auto, 32px 32px, 32px 32px;
}

button, a, textarea, select { outline: none; }
button:focus-visible, a:focus-visible, textarea:focus-visible, select:focus-visible {
  box-shadow: 0 0 0 3px rgba(21, 21, 21, 0.16);
}

.site-header {
  width: min(1120px, calc(100% - 40px));
  height: 84px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid rgba(21, 21, 21, 0.1);
}

.brand, .rail-brand { display: flex; align-items: center; gap: 11px; }
.brand { color: var(--ink); text-decoration: none; font-size: 17px; font-weight: 780; letter-spacing: -0.02em; }
.brand-mark {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: var(--ink);
  color: #fff;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.14);
}
.header-note { color: #89928f; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; }

.landing {
  width: min(900px, calc(100% - 40px));
  margin: 0 auto;
  padding: 76px 0 72px;
}
.hero { position: relative; max-width: 730px; margin: 0 auto 38px; padding-bottom: 22px; text-align: center; }
.eyebrow {
  display: inline-flex;
  margin-bottom: 17px;
  padding: 6px 10px;
  border: 1px solid rgba(21, 21, 21, 0.12);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.72);
  color: #575754;
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  backdrop-filter: blur(10px);
}
.hero-proof { margin-top: 20px; display: flex; align-items: center; justify-content: center; gap: 12px; color: #777773; font-size: 11px; }
.hero-proof i { width: 3px; height: 3px; border-radius: 50%; background: #aaa; }
.hero::after { content: ""; position: absolute; left: 50%; bottom: 0; width: 46px; height: 3px; border-radius: 99px; background: #151515; transform: translateX(-50%); }
.eyebrow, .section-kicker {
  color: var(--green);
  font-size: 12px;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}
.hero h1 {
  margin: 0 0 16px;
  color: var(--ink);
  font-size: clamp(42px, 7vw, 64px);
  line-height: 1.06;
  letter-spacing: -0.055em;
}
.hero p { max-width: 640px; margin: 0 auto; color: var(--muted); font-size: 15px; line-height: 1.7; }

.research-card {
  max-width: 780px;
  margin: 0 auto;
  padding: 28px;
  position: relative;
  border: 1px solid #d0d0cc;
  border-top: 3px solid #151515;
  border-radius: 18px;
  background: #fff;
  box-shadow: 0 26px 70px rgba(0, 0, 0, 0.1);
}
.field-head { display: flex; justify-content: space-between; margin-bottom: 12px; }
.field-head label { font-size: 15px; font-weight: 700; }
.field-head span { color: #929b97; font-size: 12px; }
textarea {
  width: 100%;
  min-height: 142px;
  padding: 17px 18px;
  resize: vertical;
  border: 1px solid #cfcfcb;
  border-radius: 13px;
  background: #f8f8f6;
  color: var(--ink);
  font-size: 16px;
  line-height: 1.7;
  transition: border-color 160ms, box-shadow 160ms, background 160ms;
}
textarea::placeholder { color: #9ca5a1; }
textarea:focus { border-color: var(--green); background: #fff; box-shadow: inset 0 0 0 1px #151515; }
.example-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 13px 0 24px; }
.example-row > span { color: #929b97; font-size: 12px; }
.example-chip {
  padding: 7px 11px;
  border: 1px solid #dededb;
  border-radius: 999px;
  background: #fff;
  color: #59645f;
  font-size: 12px;
  cursor: pointer;
}
.example-chip::before { content: ""; width: 5px; height: 5px; display: inline-block; margin-right: 7px; border-radius: 50%; background: #b5b5b1; vertical-align: 2px; transition: background 160ms; }
.example-chip:hover { border-color: #777; color: #111; background: #f0f0ed; }
.example-chip:hover::before { background: #111; }
.form-footer { display: flex; align-items: end; justify-content: space-between; gap: 18px; }
.engine-picker { min-height: 48px; display: inline-flex; align-items: center; gap: 10px; padding: 7px 12px; border: 1px solid #dededb; border-radius: 11px; background: #f8f8f6; color: #555; }
.engine-picker > svg, .primary-button svg { width: 18px; height: 18px; flex: 0 0 auto; }
.engine-picker > span { display: grid; gap: 1px; }
.engine-picker small { color: #92928e; font-size: 9px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; }
.engine-picker select { min-width: 132px; padding: 0 18px 0 0; border: 0; background: transparent; color: #151515; font-size: 12px; font-weight: 700; cursor: pointer; }
.engine-picker:focus-within { border-color: #777; background: #fff; }
.primary-button, .dark-button {
  border: 0;
  background: var(--ink);
  color: #fff;
  cursor: pointer;
  transition: transform 160ms, background 160ms, box-shadow 160ms;
}
.primary-button {
  min-width: 190px;
  height: 48px;
  padding: 0 19px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-radius: 12px;
  font-weight: 700;
}
.primary-button:hover, .dark-button:hover { transform: translateY(-1px); background: var(--green-dark); box-shadow: 0 10px 22px rgba(0, 0, 0, 0.18); }
.primary-button:disabled { opacity: 0.55; cursor: wait; }
.form-note { margin: 14px 0 0; font-size: 13px; }
.form-hint { margin: 13px 0 0; color: #92928e; font-size: 11px; text-align: center; }
.form-note.warning { color: #555; }
.form-note.error { color: #111; }

.workspace { min-height: 100vh; display: grid; grid-template-columns: 286px minmax(0, 1fr); }
.workspace-rail {
  position: sticky;
  top: 0;
  height: 100vh;
  padding: 25px 20px 20px;
  display: flex;
  flex-direction: column;
  gap: 24px;
  overflow-y: auto;
  border-right: 0;
  background: #151515;
  color: #fff;
}
.workspace-rail .brand-mark { background: #fff; color: #151515; box-shadow: none; }
.workspace-rail .rail-brand span:last-child, .workspace-rail .section-kicker, .workspace-rail .progress-card p { color: #8d8d89; }
.workspace-rail .topic-card { border-color: #333; background: #1d1d1d; }
.workspace-rail .source-badge { border-color: #3b3b3b; background: #292929; color: #d7d7d3; }
.workspace-rail .progress-head { color: #bdbdb8; }
.workspace-rail .progress-head strong { color: #fff; }
.workspace-rail .progress-track { background: #3a3a3a; }
.workspace-rail .progress-track span { background: #fff; }
.workspace-rail .task-nav-item { color: #fff; }
.workspace-rail .task-nav-item:hover { background: #222; }
.workspace-rail .task-nav-item.active { border-color: #555; background: #2b2b2b; }
.workspace-rail .task-index, .workspace-rail .task-nav-copy small { color: #888; }
.workspace-rail .task-nav-copy strong { color: #f4f4f1; }
.workspace-rail .status-dot { background: #666; }
.workspace-rail .status-dot.completed { background: #fff; }
.workspace-rail .ghost-button { border-color: #3b3b3b; background: #202020; color: #e7e7e3; }
.workspace-rail .ghost-button:hover { border-color: #777; background: #292929; color: #fff; }
.rail-brand strong { display: block; font-size: 15px; }
.rail-brand span:last-child { display: block; margin-top: 2px; color: #929a97; font-size: 10px; letter-spacing: 0.08em; text-transform: uppercase; }
.topic-card { padding: 16px; border: 1px solid var(--line); border-radius: 13px; background: #fff; }
.topic-card h2 { margin: 9px 0 14px; font-size: 15px; line-height: 1.55; }
.source-badge { display: inline-flex; padding: 5px 8px; border: 1px solid #dededb; border-radius: 6px; background: var(--soft); color: #555; font-size: 11px; }
.progress-card { display: grid; gap: 9px; }
.progress-head { display: flex; justify-content: space-between; color: var(--muted); font-size: 12px; }
.progress-head strong { color: var(--green); }
.progress-track { height: 6px; overflow: hidden; border-radius: 999px; background: #dededb; }
.progress-track span { display: block; height: 100%; border-radius: inherit; background: var(--green); transition: width 420ms ease; }
.progress-card p { margin: 0; color: #909995; font-size: 11px; }
.task-nav { display: grid; gap: 7px; }
.task-nav > .section-kicker { margin-bottom: 3px; }
.task-nav-item {
  width: 100%;
  padding: 10px 9px;
  display: grid;
  grid-template-columns: 27px minmax(0, 1fr) 8px;
  align-items: center;
  gap: 8px;
  border: 1px solid transparent;
  border-radius: 10px;
  background: transparent;
  text-align: left;
  cursor: pointer;
}
.task-nav-item:hover { background: #efefed; }
.task-nav-item.active { border-color: #bdbdb9; background: #e9e9e6; }
.task-index { color: #9ba39f; font: 600 11px/1 ui-monospace, monospace; }
.task-nav-copy { min-width: 0; }
.task-nav-copy strong { display: block; overflow: hidden; color: #34403b; font-size: 12px; text-overflow: ellipsis; white-space: nowrap; }
.task-nav-copy small { color: #929b97; font-size: 10px; }
.status-dot { width: 7px; height: 7px; border-radius: 50%; background: #c3cac6; }
.status-dot.in_progress { background: #555; box-shadow: 0 0 0 4px rgba(0, 0, 0, 0.08); }
.status-dot.completed { background: var(--green); }
.status-dot.failed { background: #111; outline: 2px solid #aaa; }
.rail-actions { margin-top: auto; display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }

.ghost-button, .danger-button {
  min-height: 38px;
  padding: 0 12px;
  border: 1px solid #d7dfda;
  border-radius: 9px;
  background: #fff;
  color: #4c5853;
  font-size: 12px;
  font-weight: 650;
  cursor: pointer;
}
.ghost-button:hover { border-color: #888; color: #111; background: #f3f3f1; }
.ghost-button:disabled { opacity: 0.45; cursor: not-allowed; }
.danger-button { color: #222; border-color: #aaa; background: #fff; }

.work-area { width: 100%; max-width: 1180px; margin: 0 auto; padding: 26px 32px 72px; min-width: 0; }
.work-header { min-height: 62px; display: flex; align-items: start; justify-content: space-between; gap: 20px; }
.work-header p { margin: 7px 0 0; color: var(--muted); font-size: 12px; }
.elapsed-time { margin-left: auto; padding: 6px 9px; border: 1px solid var(--line); border-radius: 8px; background: rgba(255,255,255,.7); color: #666; font: 11px/1 ui-monospace, monospace; }
.live-indicator { display: inline-flex; align-items: center; gap: 8px; color: #55605c; font-size: 13px; font-weight: 700; }
.live-indicator i { width: 8px; height: 8px; border-radius: 50%; background: #8a9490; }
.live-indicator.active i { background: var(--green); box-shadow: 0 0 0 5px rgba(0, 0, 0, 0.1); animation: pulse 1.8s infinite; }
@keyframes pulse { 50% { box-shadow: 0 0 0 8px rgba(0, 0, 0, 0); } }
.alert-banner { margin: 12px 0 18px; padding: 14px 16px; display: flex; align-items: center; justify-content: space-between; gap: 16px; border: 1px solid #aaa; border-radius: 11px; background: #f2f2f0; color: #222; font-size: 13px; }
.alert-banner > div { display: grid; gap: 4px; }
.activity-panel { margin: 8px 0 18px; border: 1px solid var(--line); border-radius: 12px; background: #fff; }
.activity-panel summary { padding: 13px 15px; display: flex; justify-content: space-between; cursor: pointer; font-size: 12px; font-weight: 700; }
.activity-panel summary small { color: #909995; font-weight: 500; }
.activity-panel ol { max-height: 180px; margin: 0; padding: 0 15px 14px; overflow-y: auto; list-style: none; }
.activity-panel li { padding: 7px 0; display: grid; grid-template-columns: 24px 1fr; gap: 9px; border-top: 1px solid #edf0ee; }
.activity-panel li > span { color: #9aa39f; font: 11px/1.6 ui-monospace, monospace; }
.activity-panel p { margin: 0; color: #5f6a66; font-size: 12px; line-height: 1.6; }
.loading-state { min-height: 420px; display: grid; place-content: center; justify-items: center; text-align: center; }
.loader { width: 34px; height: 34px; border: 3px solid #ddd; border-top-color: var(--green); border-radius: 50%; animation: spin 0.9s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.loading-state h2 { margin: 18px 0 7px; font-size: 20px; }
.loading-state p { margin: 0; color: var(--muted); font-size: 13px; }

.content-card { margin-top: 18px; border: 1px solid var(--line); border-radius: 16px; background: #fff; box-shadow: 0 14px 38px rgba(0, 0, 0, 0.05); }
.task-detail-card { padding: 24px; }
.content-card-header, .report-header { display: flex; align-items: start; justify-content: space-between; gap: 20px; }
.content-card-header h2, .report-header h2 { margin: 7px 0 7px; font-size: 23px; letter-spacing: -0.025em; }
.content-card-header p, .report-header p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.65; }
.status-pill { padding: 6px 9px; border-radius: 7px; background: #f0f2f1; color: #67716d; font-size: 11px; font-weight: 700; white-space: nowrap; }
.status-pill.in_progress { background: #e7e7e4; color: #333; }
.status-pill.completed { background: #111; color: #fff; }
.status-pill.failed { border: 1px solid #777; background: #fff; color: #111; }
.query-line { margin: 20px 0; padding: 11px 13px; display: flex; align-items: start; gap: 12px; border-radius: 9px; background: #f5f7f5; }
.query-line span { padding-top: 2px; color: #838c88; font-size: 11px; white-space: nowrap; }
.query-line code { color: #34413c; font: 12px/1.55 ui-monospace, "SFMono-Regular", Consolas, monospace; overflow-wrap: anywhere; }
.notice-list { margin-bottom: 18px; padding: 13px 15px; border-left: 3px solid #555; background: #f4f4f2; }
.notice-list h3 { margin: 0 0 7px; font-size: 12px; }
.notice-list ul { margin: 0; padding-left: 18px; color: #555; font-size: 12px; line-height: 1.65; }
.task-grid { display: grid; grid-template-columns: minmax(240px, 0.72fr) minmax(0, 1.5fr); gap: 16px; align-items: start; }
.sub-card { min-width: 0; padding: 17px; border: 1px solid #e1e1de; border-radius: 12px; background: #fafaf9; }
.sub-card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.sub-card-head h3 { margin: 0; font-size: 13px; }
.sub-card-head > span { color: #8b9490; font-size: 11px; }
.source-list { margin: 0; padding: 0; display: grid; gap: 9px; list-style: none; }
.source-list li { padding: 11px; border: 1px solid #e5eae7; border-radius: 9px; background: #fff; }
.source-meta { margin-bottom: 7px; display: flex; align-items: center; justify-content: space-between; gap: 8px; color: #999; font-size: 9px; letter-spacing: .03em; }
.quality-badge { padding: 3px 6px; border-radius: 999px; background: #f0f0ed; color: #676762; font-size: 9px; font-weight: 700; letter-spacing: 0; }
.quality-badge.authority { background: #171717; color: #fff; }
.source-list a { display: flex; justify-content: space-between; gap: 8px; color: #111; font-size: 12px; font-weight: 700; text-decoration: none; }
.source-list a:hover span:first-child { text-decoration: underline; text-underline-offset: 3px; }
.source-list a svg { width: 16px; height: 16px; flex: 0 0 auto; }
.source-list p { margin: 7px 0 0; color: #737d79; font-size: 11px; line-height: 1.55; }
.empty-copy { margin: 0; color: #8a9490; font-size: 12px; }
.typing-dot { color: #555 !important; }
.tool-panel { margin-top: 16px; border: 1px solid #e3e8e5; border-radius: 10px; }
.tool-panel > summary { padding: 11px 13px; color: #5f6a66; font-size: 12px; font-weight: 700; cursor: pointer; }
.tool-list { padding: 0 12px 12px; display: grid; gap: 10px; }
.tool-list article { padding: 12px; border-radius: 8px; background: #f6f8f6; }
.tool-list header { display: flex; justify-content: space-between; color: #4e5b56; font-size: 11px; }
.tool-list pre { max-height: 260px; margin: 9px 0 0; padding: 10px; overflow: auto; border-radius: 6px; background: #fff; color: #46524d; font: 11px/1.55 ui-monospace, monospace; white-space: pre-wrap; }

.report-card { overflow: hidden; }
.report-header { padding: 22px 24px; border-bottom: 1px solid var(--line); }
.report-actions { display: flex; flex-wrap: wrap; justify-content: end; gap: 8px; }
.view-switch { padding: 3px; display: flex; border-radius: 9px; background: #ececea; }
.view-switch button { padding: 0 11px; border: 0; border-radius: 7px; background: transparent; color: #666; font-size: 11px; cursor: pointer; }
.view-switch button.active { background: #fff; color: var(--ink); box-shadow: 0 2px 7px rgba(0, 0, 0, 0.1); }
.dark-button { min-height: 38px; padding: 0 13px; border-radius: 9px; font-size: 12px; font-weight: 700; }
.icon-button { width: 38px; height: 38px; display: grid; place-items: center; border: 1px solid #d4d4d1; border-radius: 9px; background: #fff; color: #222; cursor: pointer; transition: transform 160ms, background 160ms; }
.icon-button:hover { transform: translateY(-1px); background: #f1f1ef; }
.icon-button.dark { border-color: #111; background: #111; color: #fff; }
.icon-button.dark:hover { background: #000; }
.icon-button svg { width: 18px; height: 18px; }
.markdown-source { margin: 0; padding: 26px; overflow: auto; background: #151515; color: #efefed; font: 12px/1.75 ui-monospace, "SFMono-Regular", Consolas, monospace; white-space: pre-wrap; overflow-wrap: anywhere; }

.markdown-body { color: #333; font-size: 14px; line-height: 1.78; overflow-wrap: anywhere; }
.markdown-body.compact { font-size: 13px; }
.report-markdown { max-width: 850px; margin: 0 auto; padding: 32px 38px 46px; }
.markdown-body :deep(h1) { margin: 0 0 26px; color: var(--ink); font-size: 30px; letter-spacing: -0.035em; }
.markdown-body :deep(h2) { margin: 30px 0 12px; padding-bottom: 8px; border-bottom: 1px solid #e5eae7; color: var(--ink); font-size: 19px; }
.markdown-body :deep(h3) { margin: 23px 0 9px; color: #222; font-size: 15px; }
.markdown-body :deep(p) { margin: 8px 0 13px; }
.markdown-body :deep(ul), .markdown-body :deep(ol) { padding-left: 22px; }
.markdown-body :deep(li) { margin: 5px 0; }
.markdown-body :deep(a) { color: #111; font-weight: 650; text-decoration-thickness: 1px; text-underline-offset: 3px; }
.markdown-body :deep(a:hover) { text-decoration-thickness: 2px; }
.markdown-body :deep(blockquote) { margin: 16px 0; padding: 10px 15px; border-left: 3px solid #222; background: #f3f3f1; color: #555; }
.markdown-body :deep(code) { padding: 2px 5px; border-radius: 4px; background: #ededeb; color: #222; font: 0.9em ui-monospace, monospace; }
.markdown-body :deep(pre) { padding: 15px; overflow: auto; border-radius: 9px; background: #151515; color: #efefed; }
.markdown-body :deep(pre code) { padding: 0; background: transparent; color: inherit; }
.markdown-body :deep(table) { width: 100%; margin: 16px 0; border-collapse: collapse; font-size: 12px; }
.markdown-body :deep(th), .markdown-body :deep(td) { padding: 9px 10px; border: 1px solid #dfe5e1; text-align: left; }
.markdown-body :deep(th) { background: #f3f6f4; }

.toast { position: fixed; right: 24px; bottom: 24px; z-index: 20; padding: 11px 15px; border-radius: 9px; background: #151515; color: #fff; box-shadow: 0 14px 36px rgba(0, 0, 0, 0.25); font-size: 12px; }
.toast-enter-active, .toast-leave-active { transition: opacity 160ms, transform 160ms; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(8px); }

@media (max-width: 980px) {
  .workspace { grid-template-columns: 238px minmax(0, 1fr); }
  .work-area { padding-inline: 22px; }
  .task-grid { grid-template-columns: 1fr; }
}

@media (max-width: 760px) {
  .site-header { height: 68px; }
  .landing { padding-top: 46px; }
  .hero h1 { font-size: 42px; }
  .hero p { font-size: 15px; }
  .research-card { padding: 20px; border-radius: 16px; }
  .form-footer { align-items: stretch; flex-direction: column; }
  .engine-picker { width: 100%; }
  .engine-picker > span { width: 100%; }
  .engine-picker select { width: 100%; }
  .primary-button { width: 100%; }
  .workspace { display: block; }
  .workspace-rail { position: static; width: 100%; height: auto; padding: 16px; border-right: 0; border-bottom: 1px solid var(--line); }
  .rail-brand, .topic-card, .progress-card, .rail-actions { width: 100%; }
  .task-nav { display: flex; overflow-x: auto; padding-bottom: 4px; }
  .task-nav > .section-kicker { display: none; }
  .task-nav-item { min-width: 190px; }
  .rail-actions { margin-top: 0; }
  .work-area { padding: 20px 14px 50px; }
  .content-card-header, .report-header { flex-direction: column; }
  .report-actions { width: 100%; justify-content: start; }
  .report-markdown { padding: 24px 20px 36px; }
}

@media (max-width: 480px) {
  .landing, .site-header { width: min(100% - 24px, 900px); }
  .landing { padding-top: 30px; }
  .hero { text-align: left; }
  .hero::after { left: 0; transform: none; }
  .hero h1 { font-size: 38px; }
  .example-row { align-items: stretch; }
  .example-row > span { width: 100%; }
  .example-chip { flex: 1 1 calc(50% - 8px); text-align: left; }
  .form-footer { margin-top: 18px; }
  .task-detail-card { padding: 17px; }
  .work-header { align-items: start; }
  .view-switch { width: 100%; }
  .view-switch button { flex: 1; min-height: 32px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { scroll-behavior: auto !important; animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
</style>
