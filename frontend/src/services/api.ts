const baseURL =
  (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

export interface ResearchRequest {
  topic: string;
  search_api?: string;
}

export interface ResearchStreamEvent {
  type: string;
  [key: string]: unknown;
}

export interface SearchBackendOption {
  value: string;
  label: string;
  description?: string;
}

export interface SearchBackendsResponse {
  default: string;
  options: SearchBackendOption[];
}

export interface StreamOptions {
  signal?: AbortSignal;
}

async function readErrorDetail(response: Response): Promise<string> {
  const raw = await response.text().catch(() => "");
  if (!raw) return "";
  try {
    const payload = JSON.parse(raw) as { detail?: unknown };
    return typeof payload.detail === "string" ? payload.detail : raw;
  } catch {
    return raw;
  }
}

export async function fetchSearchBackends(): Promise<SearchBackendsResponse> {
  const response = await fetch(`${baseURL}/search/backends`);
  if (!response.ok) {
    throw new Error(`无法获取可用搜索源，状态码：${response.status}`);
  }
  return (await response.json()) as SearchBackendsResponse;
}

export async function runResearchStream(
  payload: ResearchRequest,
  onEvent: (event: ResearchStreamEvent) => void,
  options: StreamOptions = {}
): Promise<void> {
  let response: Response;
  try {
    response = await fetch(`${baseURL}/research/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "text/event-stream"
      },
      body: JSON.stringify(payload),
      signal: options.signal
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new Error("无法连接研究服务，请确认后端已启动并检查 API 地址。", { cause: error });
  }

  if (!response.ok) {
    const errorText = await readErrorDetail(response);
    throw new Error(
      errorText || `研究请求失败，状态码：${response.status}`
    );
  }

  const body = response.body;
  if (!body) {
    throw new Error("浏览器不支持流式响应，无法获取研究进度");
  }

  const reader = body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  const dispatchEvent = (rawEvent: string): boolean => {
    const dataLines = rawEvent
      .split("\n")
      .filter((line) => line.startsWith("data:"))
      .map((line) => line.slice(5).trimStart());
    if (!dataLines.length) return false;

    const dataPayload = dataLines.join("\n").trim();
    if (!dataPayload) return false;
    try {
      const event = JSON.parse(dataPayload) as ResearchStreamEvent;
      onEvent(event);
      return event.type === "error" || event.type === "done";
    } catch (error) {
      console.error("解析流式事件失败：", error, dataPayload);
      return false;
    }
  };

  try {
    while (true) {
      const { value, done } = await reader.read();
      buffer += decoder.decode(value || new Uint8Array(), { stream: !done });
      buffer = buffer.replace(/\r\n/g, "\n");

      let boundary = buffer.indexOf("\n\n");
      while (boundary !== -1) {
        const rawEvent = buffer.slice(0, boundary).trim();
        buffer = buffer.slice(boundary + 2);

        if (rawEvent && dispatchEvent(rawEvent)) return;
        boundary = buffer.indexOf("\n\n");
      }

      if (done) {
        if (buffer.trim()) dispatchEvent(buffer.trim());
        break;
      }
    }
  } finally {
    reader.releaseLock();
  }
}
