import trafilatura
from crewai.tools import tool

@tool("web_article_reader")
def web_article_reader(url: str) -> str:
    """Extract full text of an article URL. Use to pull exact stats/quotes from a cited source."""
    try:
        html = trafilatura.fetch_url(url)
        if not html:
            return f"Could not fetch {url}"
        t = trafilatura.extract(html, include_links=False, include_images=False)
        return t[:3000] if t else "Could not extract."
    except Exception as e:
        return f"Reader error: {e}"