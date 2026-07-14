"""Utility helpers for normalizing agent generated text."""

from __future__ import annotations

import re
from collections.abc import Iterable
from urllib.parse import urlsplit

REPORT_SECTIONS = (
    "背景概览",
    "核心洞见",
    "证据与数据",
    "风险与挑战",
    "参考来源",
)


def strip_tool_calls(text: str) -> str:
    """移除文本中的工具调用标记，包括参数里包含数组的情况。"""

    if not text:
        return text

    marker = "[TOOL_CALL:"
    output: list[str] = []
    cursor = 0

    while True:
        start = text.find(marker, cursor)
        if start == -1:
            output.append(text[cursor:])
            break

        output.append(text[cursor:start])
        depth = 1
        quote: str | None = None
        escaped = False
        index = start + 1

        while index < len(text):
            char = text[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
            elif char in {'"', "'"}:
                quote = char
            elif char == "[":
                depth += 1
            elif char == "]":
                depth -= 1
                if depth == 0:
                    index += 1
                    break
            index += 1

        cursor = index

    return "".join(output)


def normalize_markdown_report(text: str, topic: str) -> str:
    """Return a canonical Markdown report with predictable top-level sections."""

    cleaned = strip_tool_calls(text or "")
    cleaned = cleaned.replace("\r\n", "\n").strip()
    cleaned = re.sub(r"^\s*```(?:markdown|md)?\s*\n", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\n```\s*$", "", cleaned).strip()

    safe_topic = (topic or "深度研究报告").strip().replace("\n", " ")
    if not cleaned:
        cleaned = "暂无可用信息。"

    if not re.search(r"^#\s+", cleaned, flags=re.MULTILINE):
        cleaned = f"# {safe_topic}\n\n{cleaned}"

    missing_sections = [
        section
        for section in REPORT_SECTIONS
        if not re.search(
            rf"^##\s+{re.escape(section)}\s*$",
            cleaned,
            flags=re.MULTILINE,
        )
    ]
    if missing_sections:
        placeholders = "\n\n".join(
            f"## {section}\n\n暂无相关信息。" for section in missing_sections
        )
        cleaned = f"{cleaned.rstrip()}\n\n{placeholders}"

    return f"{cleaned.rstrip()}\n"


def replace_reference_section(
    report: str,
    source_summaries: Iterable[str],
) -> str:
    """Replace the model-written references with verified clickable sources."""

    references: list[tuple[str, str]] = []
    seen_urls: set[str] = set()

    for summary in source_summaries:
        for raw_line in (summary or "").splitlines():
            line = raw_line.strip().lstrip("-*• ").strip()
            match = re.match(r"^(.*?)\s+:\s+(https?://\S+)\s*$", line, re.IGNORECASE)
            if not match:
                continue

            title = match.group(1).strip() or "参考来源"
            url = match.group(2).rstrip(".,;，。；、")
            parsed = urlsplit(url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                continue
            if url in seen_urls:
                continue

            seen_urls.add(url)
            safe_title = (
                title.replace("\\", "\\\\")
                .replace("[", "\\[")
                .replace("]", "\\]")
            )
            references.append((safe_title, url.replace(">", "%3E")))

    if not references:
        return report

    reference_body = "\n".join(f"- [{title}](<{url}>)" for title, url in references)
    section = f"## 参考来源\n\n{reference_body}"
    pattern = re.compile(
        r"^##\s+参考来源\s*$.*?(?=^##\s+|\Z)",
        flags=re.MULTILINE | re.DOTALL,
    )
    if pattern.search(report):
        report = pattern.sub(section + "\n", report, count=1)
    else:
        report = f"{report.rstrip()}\n\n{section}\n"

    return f"{report.rstrip()}\n"
