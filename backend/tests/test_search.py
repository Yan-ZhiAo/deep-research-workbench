"""Tests for search result cleanup and relevance ordering."""

import unittest

from services.search import _clean_search_payload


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


if __name__ == "__main__":
    unittest.main()
