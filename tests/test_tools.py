import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from calculator import calculate
from notes import NotesStore
from research import search_tavily, lookup_wikipedia, get_datetime, make_roadmap


class ToolTests(unittest.TestCase):
    def test_calculator(self):
        result = calculate("(12 + 8) * 3 / 2")
        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], 30)
        self.assertEqual(len(result["steps"]), 3)
        self.assertEqual(calculate("2**3 + 4")["result"], 12)

    def test_calculator_invalid(self):
        for expression in ("1/0", "__import__('os')", "2**10000", "True", "abc", "1e309"):
            self.assertFalse(calculate(expression)["ok"], expression)

    def test_notes_persistence_and_delete(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "notes.json"
            store = NotesStore(path)
            saved = store.manage("save", "AI research", "Notes about retrieval")
            self.assertTrue(saved["ok"])
            note_id = saved["note"]["id"]
            reopened = NotesStore(path)
            self.assertEqual(reopened.manage("list")["count"], 1)
            self.assertEqual(reopened.manage("search", query="RETRIEVAL")["count"], 1)
            self.assertFalse(reopened.manage("delete", note_id="wrong")["ok"])
            self.assertTrue(reopened.manage("delete", note_id=note_id)["ok"])
            self.assertEqual(reopened.manage("list")["count"], 0)

    def test_notes_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            store = NotesStore(Path(directory) / "notes.json")
            self.assertFalse(store.manage("save", title="test")["ok"])
            self.assertFalse(store.manage("search")["ok"])

    def test_time(self):
        result = get_datetime("Asia/Karachi")
        self.assertTrue(result["ok"])
        self.assertTrue(result["current_day"] <= result["last_day_of_month"])
        self.assertTrue(get_datetime("America/New_York")["ok"])
        self.assertFalse(get_datetime("Invalid/Zone")["ok"])

    def test_roadmap(self):
        result = make_roadmap("ai engineering", 5)
        self.assertEqual(result["total_planned_hours"], 25)
        self.assertEqual(len(result["weeks"]), 5)
        self.assertFalse(make_roadmap("other", 5)["ok"])
        self.assertFalse(make_roadmap("ai engineering", 0)["ok"])

    @patch.dict(os.environ, {"TAVILY_API_KEY": "test-key"})
    def test_tavily(self):
        def mock_request(url, payload, headers):
            self.assertEqual(url, "https://api.tavily.com/search")
            self.assertEqual(payload["topic"], "news")
            self.assertEqual(payload["time_range"], "week")
            self.assertEqual(headers["Authorization"], "Bearer test-key")
            return {"results": [{"title": "Test news", "url": "https://example.org/news", "content": "Example"}]}
        result = search_tavily("AI news", True, mock_request)
        self.assertTrue(result["ok"])
        self.assertEqual(result["results"][0]["url"], "https://example.org/news")

    @patch.dict(os.environ, {"TAVILY_API_KEY": ""})
    def test_tavily_missing_key(self):
        self.assertFalse(search_tavily("AI news")["ok"])

    def test_wikipedia(self):
        def mock_request(url, headers):
            self.assertIn("en.wikipedia.org/w/api.php", url)
            self.assertIn("User-Agent", headers)
            return {"query": {"pages": [{"pageid": 1, "title": "Machine learning",
                                         "extract": "Example background.", "fullurl": "https://en.wikipedia.org/wiki/Machine_learning"}]}}
        result = lookup_wikipedia("machine learning", mock_request)
        self.assertTrue(result["ok"])
        self.assertEqual(result["results"][0]["title"], "Machine learning")

    def test_research_failures(self):
        def fail(*args, **kwargs):
            raise OSError("offline")
        with patch.dict(os.environ, {"TAVILY_API_KEY": "test-key"}):
            self.assertFalse(search_tavily("AI news", True, fail)["ok"])
        self.assertFalse(lookup_wikipedia("AI", fail)["ok"])


if __name__ == "__main__":
    unittest.main()
