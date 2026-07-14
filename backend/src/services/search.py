"""Search dispatch helpers and fallback providers."""

from __future__ import annotations

import html
import io
import logging
import re
from contextlib import redirect_stdout
from typing import Any, Optional, Tuple
from urllib.parse import parse_qs, urlparse
from xml.etree import ElementTree

import requests
from hello_agents.tools import SearchTool

try:
    from ddgs import DDGS
except Exception:  # pragma: no cover - optional dependency guard
    DDGS = None  # type: ignore[assignment]

from config import Configuration
from utils import (
    deduplicate_and_format_sources,
    format_sources,
    get_config_value,
)

logger = logging.getLogger(__name__)
logging.getLogger("primp").setLevel(logging.WARNING)
logging.getLogger("ddgs").setLevel(logging.WARNING)

MAX_TOKENS_PER_SOURCE = 2000
CHARS_PER_TOKEN = 4
SEARCH_RESULT_LIMIT = 8
DIRECT_DDGS_FALLBACK_APIS = {"duckduckgo"}
SEARCH_APIS_TO_NORMALIZE = {"advanced", "google", "hybrid"}
REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
    )
}
BING_RSS_URL = "https://www.bing.com/search"
_GLOBAL_SEARCH_TOOL: SearchTool | None = None

BACKEND_LABELS = {
    "duckduckgo": "DuckDuckGo 兼容搜索",
    "bing": "Bing 搜索",
    "tavily": "Tavily",
    "perplexity": "Perplexity",
    "searxng": "SearXNG",
}

DIRECT_DDGS_BACKENDS: dict[str, str | None] = {
    "duckduckgo": None,
}

LOW_VALUE_HOST_FRAGMENTS = (
    "hanime",
    "porn",
    "xvideos",
    "xnxx",
)
LOW_VALUE_PATH_FRAGMENTS = (
    "/login",
    "/register",
    "/signup",
    "/sign-up",
    "/account",
)
LOW_VALUE_TITLE_KEYWORDS = (
    "注册",
    "登录",
    "登入",
    "sign in",
    "sign up",
    "login",
    "register",
)


def _get_search_tool() -> SearchTool:
    """Create the search tool without surfacing optional-backend warnings."""

    global _GLOBAL_SEARCH_TOOL
    if _GLOBAL_SEARCH_TOOL is None:
        with redirect_stdout(io.StringIO()):
            _GLOBAL_SEARCH_TOOL = SearchTool(backend="hybrid")
    return _GLOBAL_SEARCH_TOOL


def _limit_text(text: str, token_limit: int) -> str:
    char_limit = token_limit * CHARS_PER_TOKEN
    if len(text) <= char_limit:
        return text
    return text[:char_limit] + "... [truncated]"


def _html_to_text(value: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", value, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _fetch_raw_content(url: str) -> str | None:
    try:
        response = requests.get(url, headers=REQUEST_HEADERS, timeout=6)
        response.raise_for_status()
    except Exception as exc:  # pragma: no cover - network-dependent fallback
        logger.debug("Direct DDGS fallback could not fetch %s: %s", url, exc)
        return None

    return _limit_text(_html_to_text(response.text), MAX_TOKENS_PER_SOURCE)


def _fallback_search_api() -> str:
    return "duckduckgo" if DDGS is not None else "bing"


def _resolve_search_api(search_api: str) -> str:
    if search_api in SEARCH_APIS_TO_NORMALIZE:
        fallback = _fallback_search_api()
        logger.info("Search backend %s is hidden; using %s instead.", search_api, fallback)
        return fallback
    if search_api == "duckduckgo" and DDGS is None:
        logger.info("DuckDuckGo backend is unavailable; using bing instead.")
        return "bing"
    return search_api


def _is_low_value_source(source: dict[str, Any]) -> bool:
    url = str(source.get("url") or "").strip()
    title = str(source.get("title") or "").strip().lower()
    content = str(source.get("content") or "").strip().lower()
    raw_content = str(source.get("raw_content") or "").strip().lower()

    if not url:
        return True

    parsed = urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    query = parse_qs(parsed.query)

    if any(fragment in host for fragment in LOW_VALUE_HOST_FRAGMENTS):
        return True

    if "google." in host and (path == "/search" or "q" in query):
        return True

    title_and_url = f"{title} {url.lower()}"
    if any(fragment in path for fragment in LOW_VALUE_PATH_FRAGMENTS):
        if not content or any(keyword in title_and_url for keyword in LOW_VALUE_TITLE_KEYWORDS):
            return True

    if any(keyword in title_and_url for keyword in LOW_VALUE_TITLE_KEYWORDS):
        combined_length = len(content) + len(raw_content)
        if combined_length < 240:
            return True

    return False


def _relevance_terms(query: str) -> set[str]:
    """Extract lightweight Latin tokens and Chinese bigrams for result ranking."""

    terms: set[str] = set()
    for token in re.findall(r"[a-z0-9]{2,}|[\u4e00-\u9fff]{2,}", query.lower()):
        if re.fullmatch(r"[\u4e00-\u9fff]+", token):
            terms.update(token[index : index + 2] for index in range(len(token) - 1))
        else:
            terms.add(token)
    return terms


def _result_relevance_score(result: dict[str, Any], terms: set[str]) -> int:
    """Score a result by query-term overlap, with a stronger title weight."""

    if not terms:
        return 0
    title = str(result.get("title") or "").lower()
    content = " ".join(
        str(result.get(field) or "").lower()
        for field in ("content", "raw_content")
    )
    return sum(6 for term in terms if term in title) + sum(
        2 for term in terms if term in content
    )


def _optimize_bing_query(query: str) -> str:
    """Move broad search terms behind the more distinctive query concepts."""

    tokens = list(dict.fromkeys(query.split()))
    broad_terms = {"ai", "人工智能", "最新", "进展", "趋势", "研究", "分析"}
    specific = [
        token
        for token in tokens
        if token.lower() not in broad_terms and not re.fullmatch(r"20\d{2}", token)
    ]
    broad = [token for token in tokens if token not in specific]
    return " ".join([*specific, *broad]) or query


def _clean_search_payload(
    payload: dict[str, Any],
    query: str = "",
) -> dict[str, Any]:
    results = payload.get("results")
    if not isinstance(results, list):
        return payload

    cleaned: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for result in results:
        if not isinstance(result, dict) or _is_low_value_source(result):
            continue
        url = str(result.get("url") or "").strip()
        normalized_url = url.rstrip("/").lower()
        if normalized_url in seen_urls:
            continue
        seen_urls.add(normalized_url)
        cleaned.append(result)

    terms = _relevance_terms(query)
    ranked = sorted(
        enumerate(cleaned),
        key=lambda item: (-_result_relevance_score(item[1], terms), item[0]),
    )
    cleaned = [result for _, result in ranked[:SEARCH_RESULT_LIMIT]]

    if len(cleaned) != len(results):
        logger.info(
            "Removed %s low-value, duplicate, or excess search results.",
            len(results) - len(cleaned),
        )
        payload = {**payload, "results": cleaned}

    return payload


def _direct_ddgs_search(
    query: str,
    config: Configuration,
    *,
    backend: str = "duckduckgo-default",
    ddgs_backend: str | None = None,
    notices: list[str] | None = None,
) -> dict[str, Any]:
    fallback_notices = list(notices or [])

    if DDGS is None:
        fallback_notices.append("Direct DDGS fallback is unavailable because ddgs is not installed.")
        return {
            "results": [],
            "backend": backend,
            "answer": None,
            "notices": fallback_notices,
        }

    try:
        with DDGS(timeout=10) as client:  # type: ignore[operator]
            search_kwargs: dict[str, Any] = {"max_results": SEARCH_RESULT_LIMIT}
            if ddgs_backend:
                search_kwargs["backend"] = ddgs_backend
            search_results = client.text(query, **search_kwargs)
    except Exception as exc:  # pragma: no cover - network-dependent fallback
        logger.warning("Direct DDGS search failed (%s): %s", backend, exc)
        fallback_notices.append(f"{BACKEND_LABELS.get(backend, backend)} 搜索失败：{exc}")
        return {
            "results": [],
            "backend": backend,
            "answer": None,
            "notices": fallback_notices,
        }

    results: list[dict[str, str]] = []
    for entry in search_results or []:
        url = entry.get("href") or entry.get("url")
        title = entry.get("title") or url or ""
        content = entry.get("body") or entry.get("content") or ""

        if not url or not title:
            continue

        raw_content = content
        if config.fetch_full_page:
            raw_content = _fetch_raw_content(url) or content

        results.append(
            {
                "title": str(title),
                "url": str(url),
                "content": str(content),
                "raw_content": str(raw_content),
            }
        )

    if not results:
        fallback_notices.append(f"{BACKEND_LABELS.get(backend, backend)} 未返回搜索结果。")

    return {
        "results": results,
        "backend": backend,
        "answer": None,
        "notices": fallback_notices,
    }


def _direct_bing_search(
    query: str,
    config: Configuration,
    *,
    backend: str = "bing",
    notices: list[str] | None = None,
) -> dict[str, Any]:
    fallback_notices = list(notices or [])
    optimized_query = _optimize_bing_query(query)
    headers = {
        **REQUEST_HEADERS,
        "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    try:
        response = requests.get(
            BING_RSS_URL,
            params={
                "q": optimized_query,
                "format": "rss",
                "count": SEARCH_RESULT_LIMIT,
                "mkt": "zh-CN",
                "setlang": "zh-Hans",
            },
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()
        root = ElementTree.fromstring(response.content)
    except Exception as exc:  # pragma: no cover - network-dependent fallback
        logger.warning("Bing RSS search failed: %s", exc)
        fallback_notices.append(f"{BACKEND_LABELS.get(backend, backend)} 搜索失败：{exc}")
        return {
            "results": [],
            "backend": backend,
            "answer": None,
            "notices": fallback_notices,
        }

    results: list[dict[str, str]] = []
    for item in root.findall(".//item")[:SEARCH_RESULT_LIMIT]:
        url = (item.findtext("link") or "").strip()
        title = (item.findtext("title") or url or "").strip()
        content = _html_to_text(item.findtext("description") or "")

        if not url or not title:
            continue

        raw_content = content
        if config.fetch_full_page:
            raw_content = _fetch_raw_content(url) or content

        results.append(
            {
                "title": title,
                "url": url,
                "content": content,
                "raw_content": raw_content,
            }
        )

    if not results:
        fallback_notices.append(f"{BACKEND_LABELS.get(backend, backend)} 未返回搜索结果。")

    return {
        "results": results,
        "backend": backend,
        "answer": None,
        "notices": fallback_notices,
    }


def get_available_search_backends(config: Configuration | None = None) -> dict[str, Any]:
    """Return search backends that can actually run in the current environment."""

    config = config or Configuration.from_env()
    options: list[dict[str, str]] = []

    if DDGS is not None:
        options.append(
            {
                "value": "duckduckgo",
                "label": BACKEND_LABELS["duckduckgo"],
                "description": "无需 API Key，使用 DDGS 默认可用搜索策略",
            }
        )

    options.append(
        {
            "value": "bing",
            "label": BACKEND_LABELS["bing"],
            "description": "无需 API Key，通过 Bing RSS 搜索源获取结果",
        }
    )

    default_backend = _resolve_search_api(get_config_value(config.search_api))
    available_values = {item["value"] for item in options}
    if default_backend not in available_values and options:
        default_backend = options[0]["value"]

    return {
        "default": default_backend,
        "options": options,
    }


def dispatch_search(
    query: str,
    config: Configuration,
    loop_count: int,
) -> Tuple[dict[str, Any] | None, list[str], Optional[str], str]:
    """Execute configured search backend and normalise response payload."""

    search_api = _resolve_search_api(get_config_value(config.search_api))
    can_use_direct_ddgs_fallback = search_api in DIRECT_DDGS_FALLBACK_APIS

    if search_api in DIRECT_DDGS_BACKENDS:
        payload = _direct_ddgs_search(
            query,
            config,
            backend=search_api,
            ddgs_backend=DIRECT_DDGS_BACKENDS[search_api],
        )
        payload = _clean_search_payload(payload, query)
        notices = list(payload.get("notices") or [])
        backend_label = str(payload.get("backend") or search_api)
        answer_text = payload.get("answer")
        results = payload.get("results", [])
        logger.debug(
            "Search backend=%s resolved_backend=%s answer=%s results=%s",
            search_api,
            backend_label,
            bool(answer_text),
            len(results),
        )
        return payload, notices, answer_text, backend_label

    if search_api == "bing":
        payload = _direct_bing_search(
            query,
            config,
            backend=search_api,
        )
        payload = _clean_search_payload(payload, query)
        notices = list(payload.get("notices") or [])
        backend_label = str(payload.get("backend") or search_api)
        answer_text = payload.get("answer")
        results = payload.get("results", [])
        logger.debug(
            "Search backend=%s resolved_backend=%s answer=%s results=%s",
            search_api,
            backend_label,
            bool(answer_text),
            len(results),
        )
        return payload, notices, answer_text, backend_label

    try:
        raw_response = _get_search_tool().run(
            {
                "input": query,
                "backend": search_api,
                "mode": "structured",
                "fetch_full_page": config.fetch_full_page,
                "max_results": SEARCH_RESULT_LIMIT,
                "max_tokens_per_source": MAX_TOKENS_PER_SOURCE,
                "loop_count": loop_count,
            }
        )
    except Exception as exc:  # pragma: no cover - defensive logging
        if not can_use_direct_ddgs_fallback:
            logger.exception("Search backend %s failed: %s", search_api, exc)
            raise
        logger.warning("Search backend %s failed; trying direct DDGS fallback: %s", search_api, exc)
        original_notice = f"Configured {search_api} search backend failed: {exc}"
        payload = _direct_ddgs_search(
            query,
            config,
            notices=[],
        )
        if not payload.get("results") and not payload.get("answer"):
            payload["notices"] = [original_notice, *list(payload.get("notices") or [])]
        notices = list(payload.get("notices") or [])
    else:
        if isinstance(raw_response, str):
            notices = [raw_response]
            logger.warning("Search backend %s returned text notice: %s", search_api, raw_response)
            payload = {
                "results": [],
                "backend": search_api,
                "answer": None,
                "notices": notices,
            }
        else:
            payload = raw_response
            notices = list(payload.get("notices") or [])

        if (
            can_use_direct_ddgs_fallback
            and not payload.get("results")
            and not payload.get("answer")
        ):
            logger.debug("Search backend %s returned no results; trying direct DDGS fallback", search_api)
            original_notices = list(notices)
            payload = _direct_ddgs_search(
                query,
                config,
                notices=[],
            )
            if not payload.get("results") and not payload.get("answer"):
                payload["notices"] = [*original_notices, *list(payload.get("notices") or [])]
            notices = list(payload.get("notices") or [])

    payload = _clean_search_payload(payload, query)
    backend_label = str(payload.get("backend") or search_api)
    answer_text = payload.get("answer")
    results = payload.get("results", [])

    if notices:
        for notice in notices:
            logger.debug("Search notice (%s): %s", backend_label, notice)

    logger.debug(
        "Search backend=%s resolved_backend=%s answer=%s results=%s",
        search_api,
        backend_label,
        bool(answer_text),
        len(results),
    )

    return payload, notices, answer_text, backend_label


def prepare_research_context(
    search_result: dict[str, Any] | None,
    answer_text: Optional[str],
    config: Configuration,
) -> tuple[str, str]:
    """Build structured context and source summary for downstream agents."""

    sources_summary = format_sources(search_result)
    context = deduplicate_and_format_sources(
        search_result or {"results": []},
        max_tokens_per_source=MAX_TOKENS_PER_SOURCE,
        fetch_full_page=config.fetch_full_page,
    )

    if answer_text:
        context = f"AI直接答案：\n{answer_text}\n\n{context}"

    return sources_summary, context
