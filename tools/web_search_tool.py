from duckduckgo_search import DDGS
from crewai.tools import tool

@tool("ddg_search")
def ddg_search(query: str) -> str:
    """Web search via DuckDuckGo for articles/blogs/competitor pages."""
    try:
        r = list(DDGS().text(query, max_results=5))
        return "\n".join(f"{i}. {x.get('title','')} | {x.get('href','')}\n   {x.get('body','')}"
                         for i, x in enumerate(r, 1)) or "No results."
    except Exception as e:
        return f"Search error: {e}"