from duckduckgo_search import DDGS
from crewai.tools import tool

@tool("social_listening")
def social_listening(query: str) -> str:
    """Reddit/X discussions for audience signals & sentiment."""
    try:
        r = list(DDGS().text(f"{query} (site:reddit.com OR site:x.com OR site:twitter.com)", max_results=5))
        return "\n".join(f"{i}. {x.get('title','')} | {x.get('href','')}\n   {x.get('body','')}"
                         for i, x in enumerate(r, 1)) or "No social signals."
    except Exception as e:
        return f"Social error: {e}"