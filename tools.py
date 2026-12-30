"""Six tools dynamically registered with the LangGraph agent."""
import os
from typing import Literal
from langchain_core.tools import tool
from calculator import calculate
from notes import NotesStore
from research import search_tavily, lookup_wikipedia, get_datetime, make_roadmap


def build_tools(notes_path):
    store = NotesStore(notes_path)

    @tool
    def tavily_search(query: str, latest: bool = False) -> dict:
        """Search live web sources using Tavily. Set latest=True for recent news; returns source URLs."""
        return search_tavily(query, latest)

    @tool
    def wikipedia_lookup(topic: str) -> dict:
        """Retrieve introductory background knowledge and source URLs from Wikipedia."""
        return lookup_wikipedia(topic)

    @tool
    def calculator(expression: str) -> dict:
        """Safely evaluate multi-step arithmetic with numbers, parentheses and arithmetic operators."""
        return calculate(expression)

    @tool
    def date_time(timezone_name: str = "") -> dict:
        """Get current date, time, weekday and last day of the current month for an IANA timezone."""
        return get_datetime(timezone_name or os.getenv("DEFAULT_TIMEZONE", "Asia/Karachi"))

    @tool
    def notes_manager(action: Literal["save", "list", "search", "delete"],
                      title: str = "", content: str = "", query: str = "", note_id: str = "") -> dict:
        """Persist notes. Save needs title and content; list shows IDs; search needs query; delete needs exact note_id."""
        return store.manage(action, title, content, query, note_id)

    @tool
    def learning_roadmap(track: Literal["ai engineering", "backend development", "machine learning"] = "ai engineering",
                         hours_per_week: int = 5) -> dict:
        """Custom career tool: generate a five-week learning roadmap with weekly practical projects."""
        return make_roadmap(track, hours_per_week)

    return [tavily_search, wikipedia_lookup, calculator, date_time, notes_manager, learning_roadmap]
