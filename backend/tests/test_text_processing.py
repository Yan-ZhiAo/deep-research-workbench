"""Tests for agent-output cleanup and Markdown report normalization."""

import unittest

from services.text_processing import (
    normalize_markdown_report,
    replace_reference_section,
    strip_tool_calls,
)


class TextProcessingTests(unittest.TestCase):
    def test_strip_tool_calls_handles_nested_arrays(self) -> None:
        source = (
            'before[TOOL_CALL:note:{"tags":["deep_research","report"],'
            '"content":"ok"}]after'
        )

        self.assertEqual(strip_tool_calls(source), "beforeafter")

    def test_normalize_markdown_report_removes_fence_and_adds_sections(self) -> None:
        source = "```markdown\n## 核心洞见\n\n- 已验证结论\n```"

        result = normalize_markdown_report(source, "示例主题")

        self.assertTrue(result.startswith("# 示例主题\n"))
        self.assertNotIn("```", result)
        self.assertIn("## 核心洞见", result)
        self.assertIn("## 背景概览", result)
        self.assertIn("## 参考来源", result)
        self.assertTrue(result.endswith("\n"))

    def test_replace_reference_section_uses_verified_clickable_links(self) -> None:
        report = "# 示例\n\n## 参考来源\n\n- 模型生成的无效链接"
        sources = [
            "Bing 结果 : https://example.com/article?id=1\n"
            "重复结果 : https://example.com/article?id=1\n"
            "第二来源 : https://example.org/report_(final)"
        ]

        result = replace_reference_section(report, sources)

        self.assertIn("- [Bing 结果](<https://example.com/article?id=1>)", result)
        self.assertIn("- [第二来源](<https://example.org/report_(final)>)", result)
        self.assertNotIn("模型生成的无效链接", result)
        self.assertEqual(result.count("https://example.com/article?id=1"), 1)


if __name__ == "__main__":
    unittest.main()
