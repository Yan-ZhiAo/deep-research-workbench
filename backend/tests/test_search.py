"""Tests for search result cleanup and relevance ordering."""

import unittest

from services.search import (
    _canonicalize_url,
    _clean_search_payload,
    _is_public_web_url,
    get_available_search_backends,
)


class SearchCleanupTests(unittest.TestCase):
    def test_results_are_deduplicated_and_ranked_by_query_relevance(self) -> None:
        payload = {
            "results": [
                {
                    "title": "普通行业新闻",
                    "url": "https://example.com/general",
                    "content": "其他内容",
                },
                {
                    "title": "AI 智能体企业应用报告",
                    "url": "https://example.com/agent",
                    "content": "数字员工与工作流",
                },
                {
                    "title": "重复链接",
                    "url": "https://example.com/agent/",
                    "content": "AI 智能体",
                },
            ]
        }

        cleaned = _clean_search_payload(payload, "AI 智能体 企业应用")

        self.assertEqual(len(cleaned["results"]), 2)
        self.assertEqual(cleaned["results"][0]["url"], "https://example.com/agent")

    def test_tracking_parameters_are_removed_before_deduplication(self) -> None:
        payload = {
            "results": [
                {"title": "报告", "url": "https://example.com/report?utm_source=x&id=7", "content": "AI 报告"},
                {"title": "同一报告", "url": "https://example.com/report?id=7", "content": "AI 报告"},
            ]
        }

        cleaned = _clean_search_payload(payload, "AI 报告")

        self.assertEqual(len(cleaned["results"]), 1)
        self.assertEqual(cleaned["results"][0]["url"], "https://example.com/report?id=7")

    def test_ranking_is_applied_even_when_result_count_is_unchanged(self) -> None:
        payload = {
            "results": [
                {"title": "普通新闻", "url": "https://news.example/item", "content": "行业动态"},
                {"title": "制造业 AI 智能体报告", "url": "https://research.example/report", "content": "制造业落地"},
            ]
        }

        cleaned = _clean_search_payload(payload, "制造业 AI 智能体")

        self.assertEqual(cleaned["results"][0]["domain"], "research.example")
        self.assertGreater(cleaned["results"][0]["relevance_score"], 0)

    def test_results_are_diversified_across_hosts(self) -> None:
        payload = {
            "results": [
                {"title": f"AI 报告 {index}", "url": f"https://same.example/{index}", "content": "AI 智能体"}
                for index in range(5)
            ] + [
                {"title": "AI 行业研究", "url": "https://other.example/report", "content": "AI 智能体"}
            ]
        }

        cleaned = _clean_search_payload(payload, "AI 智能体")

        hosts = [item["domain"] for item in cleaned["results"]]
        self.assertLessEqual(hosts.count("same.example"), 2)
        self.assertIn("other.example", hosts)

    def test_private_targets_are_not_fetchable(self) -> None:
        self.assertFalse(_is_public_web_url("http://127.0.0.1/admin"))
        self.assertFalse(_is_public_web_url("http://localhost:8000"))
        self.assertTrue(_is_public_web_url("https://example.com/report"))

    def test_hybrid_backend_is_available_by_default(self) -> None:
        backends = get_available_search_backends()

        self.assertEqual(backends["default"], "hybrid")
        self.assertEqual(backends["options"][0]["value"], "hybrid")

    def test_canonicalize_url_drops_fragment_and_tracking(self) -> None:
        self.assertEqual(
            _canonicalize_url("HTTPS://Example.COM/a/?utm_campaign=x&q=ai#part"),
            "https://example.com/a?q=ai",
        )


if __name__ == "__main__":
    unittest.main()
