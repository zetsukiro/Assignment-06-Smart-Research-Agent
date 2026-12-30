# Assignment 06 — Smart Research and Task Agent

**Student:** Irtaza Raja  
**Domain:** AI engineering and software development careers  
**Framework:** Python, LangGraph, Google Gemini

This terminal-based assistant combines live research, Wikipedia background knowledge, safe arithmetic, local time, persistent notes and an original career learning-roadmap tool. LangGraph routes the conversation between the model and tool node until the model has enough information to answer.

## Six required tools

| Tool | Purpose |
|---|---|
| `tavily_search` | Live web search, including recent news and source links |
| `wikipedia_lookup` | Background summaries and Wikipedia article links |
| `calculator` | Multi-step arithmetic with an AST whitelist; no arbitrary code execution |
| `date_time` | Date, local time, weekday and month-end for IANA time zones |
| `notes_manager` | Save, list, search and delete durable local JSON notes |
| `learning_roadmap` | Custom five-week AI/backend/ML study plan with practical projects |

## Architecture

```text
START -> agent (Gemini + conversation history)
              |
         conditional edge
          /          \
     tool calls     no tool calls
         |                |
       tools             END
         |
         +----------> agent
```

The agent uses `StateGraph(MessagesState)`, `ToolNode`, an explicit conditional edge, and `InMemorySaver` for follow-up questions. Each tool result returns to Gemini before it decides whether another tool is needed.

Conversation history persists within the running session. Notes are stored separately in `data/notes.json` and persist after restarting the program. The calculator accepts only numeric arithmetic; the agent avoids claiming a tool succeeded if it did not.

## Setup (Windows / PowerShell)

1. Extract the ZIP. Open the `smart_research_agent` folder in VS Code.
2. Open the VS Code terminal and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

3. Open the newly created `.env` file and enter your existing API keys:

```dotenv
GOOGLE_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
DEFAULT_TIMEZONE=Asia/Karachi
```

Obtain keys from [Google AI Studio](https://aistudio.google.com/apikey) and [Tavily](https://app.tavily.com/) if needed. The default Gemini identifier is set to the lightweight model used for the student's earlier project; if your account uses another model, replace `GEMINI_MODEL` with the working model ID. The program requires internet access and valid credentials for live research and model requests. Wikipedia does not require an API key.

4. Run:

```powershell
python agent.py
```

The terminal prints the six tool names at startup and shows tool calls during execution. Use `exit` to quit; `reset` starts a new conversation without deleting notes.

## Assignment challenge scenario

Enter this entire prompt as one message:

> Search for the latest news in my field, explain the main concept using Wikipedia, calculate how many days are left until the end of this month, and save a summary to my notes.

Expected behavior:

1. Tavily obtains current news in AI engineering or software development, with links.
2. Wikipedia explains a relevant concept from the news.
3. Date and time obtains today's date and the last day of the month for the default timezone.
4. Calculator subtracts the current day from the last day, excluding today.
5. Notes Manager saves the combined summary, including source URLs and the calculated days remaining.
6. The final answer summarizes the results and reports the saved note ID if saving succeeds.

Actual news, dates, calculator output and note IDs depend on when the agent runs. If a service fails, the agent should disclose the failure and not invent information.

## Additional example prompts

- `Calculate (12 + 8) * 3 / 2.`
- `What is the current date and time in America/New_York?`
- `Explain retrieval-augmented generation using Wikipedia.`
- `Give me a learning roadmap for AI engineering with 5 hours per week.`
- `Save a note titled Study plan with the content Learn LangGraph on Monday.`
- `List my notes.`
- `Search my notes for LangGraph.`
- `Delete note with ID <actual ID from list>.`
- `What was the main concept we discussed earlier?`

## Run tests

```powershell
python -m unittest discover -s tests -v
```

The core tool tests exercise safe calculations, timezones, persistent note operations, roadmaps, mock web results and error handling without API keys. The graph integration test uses a scripted model with mock search, Wikipedia and date responses to verify tool routing, saving and follow-up memory. No external API calls are required for the tests. A live Gemini/Tavily/Wikipedia session is required to verify the full real-world challenge.

## Files

- `agent.py` — LangGraph workflow, model configuration, memory and terminal interface.
- `tools.py` — registration and schemas for the six tools.
- `research.py` — Tavily, Wikipedia, date/time and custom roadmap implementations.
- `calculator.py` — bounded safe calculator.
- `notes.py` — persistent notes manager.
- `tests/` — offline unit and graph integration tests.
- `requirements.txt` — dependencies.
- `.env.example` — API key and settings template.
- `.gitignore` — excludes secret keys, virtual environment and private saved notes.

## GitHub submission

Create a new empty GitHub repository named `Assignment-06-Smart-Research-Agent` (do not initialize with a README). In the project folder, run:

```powershell
git init
git add .
git status
git commit -m "Complete Assignment 06 Smart Research Agent"
git branch -M main
git remote add origin https://github.com/zetsukiro/Assignment-06-Smart-Research-Agent.git
git push -u origin main
```

Verify the repository contains the README and source code, but not `.env`, `.venv` or private notes. Submit your GitHub repository URL in the assignment's submission form. If a file upload is mandatory, upload the project ZIP as well.

## Documentation

- [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview)
- [Tavily Search API](https://docs.tavily.com/documentation/api-reference/endpoint/search)
- [MediaWiki Action API](https://www.mediawiki.org/wiki/API:Main_page)
- [MediaWiki TextExtracts](https://www.mediawiki.org/wiki/Extension:TextExtracts)
