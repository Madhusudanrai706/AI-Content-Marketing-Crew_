from duckduckgo_search import DDGS
from crewai.tools import tool

@tool("news_search")
def news_search(query: str) -> str:
    """Recent news/press coverage (momentum signal) via DuckDuckGo News."""
    try:
        r = list(DDGS().news(query, max_results=5))
        return "\n".join(f"{i}. [{x.get('date','')}] {x.get('title','')} ({x.get('source','')}) | {x.get('url','')}\n   {x.get('body','')}"
                         for i, x in enumerate(r, 1)) or "No news."
    except Exception as e:
        return f"News error: {e}"