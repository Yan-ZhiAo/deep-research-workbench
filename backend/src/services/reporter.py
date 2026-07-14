"""Service that consolidates task results into the final report."""

from __future__ import annotations

import json

from hello_agents import ToolAwareSimpleAgent

from config import Configuration
from models import SummaryState
from services.text_processing import (
    normalize_markdown_report,
    replace_reference_section,
)
from utils import strip_thinking_tokens


class ReportingService:
    """Generates the final structured report."""

    def __init__(
        self, report_agent: ToolAwareSimpleAgent, config: Configuration
    ) -> None:
        self._agent = report_agent
        self._config = config

    def generate_report(self, state: SummaryState) -> str:
        """Generate a structured report based on completed tasks."""

        tasks_block = []
        for task in state.todo_items:
            summary_block = task.summary or "暂无可用信息"
            sources_block = task.sources_summary or "暂无来源"
            tasks_block.append(
                f"### 任务 {task.id}: {task.title}\n"
                f"- 任务目标：{task.intent}\n"
                f"- 检索查询：{task.query}\n"
                f"- 执行状态：{task.status}\n"
                f"- 任务总结：\n{summary_block}\n"
                f"- 来源概览：\n{sources_block}\n"
            )

        note_references = []
        for task in state.todo_items:
            if task.note_id:
                note_references.append(
                    f"- 任务 {task.id}《{task.title}》：note_id={task.note_id}"
                )

        notes_section = (
            "\n".join(note_references) if note_references else "- 暂无可用任务笔记"
        )

        read_template = json.dumps(
            {"action": "read", "note_id": "<note_id>"}, ensure_ascii=False
        )
        create_conclusion_template = json.dumps(
            {
                "action": "create",
                "title": f"研究报告：{state.research_topic}",
                "note_type": "conclusion",
                "tags": ["deep_research", "report"],
                "content": "请在此沉淀最终报告要点",
            },
            ensure_ascii=False,
        )

        prompt = (
            f"研究主题：{state.research_topic}\n"
            f"任务概览：\n{''.join(tasks_block)}\n"
            f"可用任务笔记：\n{notes_section}\n"
            f"请针对每条任务笔记使用格式：[TOOL_CALL:note:{read_template}] "
            "读取内容，整合所有信息后撰写报告。\n"
            "如需输出汇总结论，可追加调用："
            f"[TOOL_CALL:note:{create_conclusion_template}] 保存报告要点。\n"
            "最终报告请使用以下 Markdown 分节：## 背景概览、## 核心洞见、"
            "## 证据与数据、## 风险与挑战、## 参考来源。\n"
            "不要把搜索结果页、登录页、注册页、广告页、成人站点或明显无关页面列为有效来源；"
            "对缺少来源支撑的时效性数据标注“待核实”，不要编造链接或事实。"
        )

        response = self._agent.run(prompt)
        self._agent.clear_history()

        report_text = response.strip()
        if self._config.strip_thinking_tokens:
            report_text = strip_thinking_tokens(report_text)

        normalized = normalize_markdown_report(report_text, state.research_topic)
        return replace_reference_section(
            normalized,
            (task.sources_summary for task in state.todo_items),
        )
