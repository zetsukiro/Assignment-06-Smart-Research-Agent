"""No live API calls: script model decisions to exercise real graph routing."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
try:
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
    from agent import create_agent
    from tools import build_tools
    HAS_GRAPH = True
except ModuleNotFoundError:
    HAS_GRAPH = False


@unittest.skipUnless(HAS_GRAPH, "Install requirements.txt to run LangGraph integration tests.")
class GraphTests(unittest.TestCase):
    def test_compound_request_and_memory(self):
        class ScriptedModel:
            def __init__(self):
                self.step = 0

            def bind_tools(self, tools):
                self.tools = tools
                return self

            def invoke(self, messages):
                calls = [
                    ("tavily_search", {"query": "AI news", "latest": True}),
                    ("wikipedia_lookup", {"topic": "Machine learning"}),
                    ("date_time", {"timezone_name": "UTC"}),
                    ("calculator", {"expression": "31-20"}),
                    ("notes_manager", {"action": "save", "title": "Test research",
                                       "content": "Mock news and background. 11 days remaining."}),
                ]
                if self.step < len(calls):
                    name, args = calls[self.step]
                    self.step += 1
                    return AIMessage(content="", tool_calls=[{"name": name, "args": args,
                                     "id": f"call-{self.step}", "type": "tool_call"}])
                self.step += 1
                if self.step == 6:
                    return AIMessage(content="Research done and note saved.")
                assert any(isinstance(m, HumanMessage) and "latest news" in m.content for m in messages)
                assert any(isinstance(m, ToolMessage) for m in messages)
                return AIMessage(content="I remember the previous research.")

        with tempfile.TemporaryDirectory() as directory:
            notes_path = Path(directory) / "notes.json"
            with patch("tools.search_tavily", return_value={"ok": True, "results": [{"title": "Mock news", "url": "https://example.org"}]}), \
                 patch("tools.lookup_wikipedia", return_value={"ok": True, "results": [{"title": "Mock concept", "url": "https://example.org/wiki"}]}), \
                 patch("tools.get_datetime", return_value={"ok": True, "current_day": 20, "last_day_of_month": 31}):
                graph = create_agent(ScriptedModel(), build_tools(notes_path), log_tools=False)
                config = {"configurable": {"thread_id": "test"}, "recursion_limit": 30}
                result = graph.invoke({"messages": [HumanMessage(content="Search latest news, explain concept, calculate days, save note.")]}, config=config)
                self.assertEqual(len([m for m in result["messages"] if isinstance(m, ToolMessage)]), 5)
                self.assertTrue(notes_path.exists())
                second = graph.invoke({"messages": [HumanMessage(content="What did we just do?")]}, config=config)
                self.assertEqual(second["messages"][-1].content, "I remember the previous research.")
