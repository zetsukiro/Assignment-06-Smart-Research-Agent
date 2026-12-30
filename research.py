"""Research, time and career-planning functions."""
import calendar
import json
import os
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def _request_json(url, payload=None, headers=None):
    request = Request(
        url, data=None if payload is None else json.dumps(payload).encode("utf-8"),
        headers=headers or {}, method="GET" if payload is None else "POST",
    )
    with urlopen(request, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def search_tavily(query, latest=False, request_json=_request_json):
    key = os.getenv("TAVILY_API_KEY", "").strip()
    if not key:
        return {"ok": False, "error": "Tavily API key is missing. Add TAVILY_API_KEY to .env."}
    if not query.strip():
        return {"ok": False, "error": "Enter a search query."}
    payload = {"query": query.strip(), "search_depth": "basic", "max_results": 4,
               "topic": "news" if latest else "general"}
    if latest:
        payload["time_range"] = "week"
    try:
        data = request_json(
            "https://api.tavily.com/search", payload,
            {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        results = [{"title": item.get("title", ""), "url": item["url"],
                    "content": item.get("content", "")[:1500],
                    "published_date": item.get("published_date")}
                   for item in data.get("results", []) if item.get("url")]
        if not results:
            return {"ok": False, "error": "No matching search results were found."}
        return {"ok": True, "query": query, "results": results}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {"ok": False, "error": "Tavily search is temporarily unavailable. Check your key or connection."}


def lookup_wikipedia(topic, request_json=_request_json):
    if not topic.strip():
        return {"ok": False, "error": "Enter a Wikipedia topic."}
    params = {"action": "query", "generator": "search", "gsrsearch": topic.strip(),
              "gsrlimit": 3, "prop": "extracts|info", "exintro": 1, "explaintext": 1,
              "exlimit": 3, "inprop": "url", "redirects": 1, "format": "json",
              "formatversion": 2}
    try:
        data = request_json("https://en.wikipedia.org/w/api.php?" + urlencode(params),
                            headers={"User-Agent": "SmartResearchTaskAgent/1.0 (educational Python project)"})
        pages = sorted(data.get("query", {}).get("pages", []), key=lambda page: page.get("index", 999))
        results = [{"title": p["title"], "summary": p.get("extract", "")[:1800],
                    "url": p.get("fullurl", f"https://en.wikipedia.org/?curid={p['pageid']}")}
                   for p in pages if p.get("extract")]
        if not results:
            return {"ok": False, "error": "No useful Wikipedia article found. Try a more specific term."}
        return {"ok": True, "topic": topic, "results": results}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {"ok": False, "error": "Wikipedia is currently unavailable. Please try again later."}


def get_datetime(timezone_name="Asia/Karachi"):
    try:
        zone = ZoneInfo(timezone_name.strip())
        now = datetime.now(zone)
        last_day = calendar.monthrange(now.year, now.month)[1]
        return {"ok": True, "timezone": timezone_name, "date": now.date().isoformat(),
                "time": now.strftime("%H:%M:%S"), "weekday": now.strftime("%A"),
                "utc_offset": now.strftime("%z"), "current_day": now.day,
                "last_day_of_month": last_day,
                "month_end": now.date().replace(day=last_day).isoformat()}
    except (ZoneInfoNotFoundError, ValueError):
        return {"ok": False, "error": "Use a valid IANA timezone, such as Asia/Karachi, Europe/London or UTC."}


_ROADMAPS = {
    "ai engineering": [
        ("Python and APIs", "Build a small FastAPI service and write tests."),
        ("LLM foundations", "Practice prompts, structured outputs and model evaluation."),
        ("RAG", "Index a document collection and evaluate retrieved answers."),
        ("AI agents", "Build a LangGraph agent with tools, memory and error handling."),
        ("Deployment", "Document, deploy and demonstrate a portfolio project."),
    ],
    "backend development": [
        ("Python and SQL", "Build a database-backed CRUD API."),
        ("API design", "Add validation, authentication and error handling."),
        ("Testing", "Write unit and integration tests."),
        ("Deployment", "Containerize the service and set up configuration."),
        ("Portfolio", "Publish documentation and a runnable demonstration."),
    ],
    "machine learning": [
        ("Data preparation", "Clean a dataset and split training and test data."),
        ("Baseline models", "Train and evaluate simple supervised models."),
        ("Model improvement", "Compare metrics, tune parameters and check leakage."),
        ("Serving", "Expose predictions through FastAPI."),
        ("Portfolio", "Document the experiment and limitations."),
    ],
}


def make_roadmap(track="ai engineering", hours_per_week=5):
    track = track.strip().lower()
    if track not in _ROADMAPS:
        return {"ok": False, "error": "Choose ai engineering, backend development or machine learning."}
    if not isinstance(hours_per_week, int) or isinstance(hours_per_week, bool) or not 1 <= hours_per_week <= 40:
        return {"ok": False, "error": "Choose 1–40 study hours per week."}
    return {"ok": True, "track": track, "hours_per_week": hours_per_week,
            "total_planned_hours": hours_per_week * 5,
            "weeks": [{"week": i, "topic": topic, "deliverable": project,
                       "hours": hours_per_week}
                      for i, (topic, project) in enumerate(_ROADMAPS[track], 1)],
            "note": "A suggested starting plan, not a guarantee of mastery or employment."}
