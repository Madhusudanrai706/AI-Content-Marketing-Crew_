import re
from config.settings import OUTPUT_DIR


def topic_slug(topic: str, maxlen: int = 60) -> str:
    """Deterministic, filename-safe slug from a topic. Same topic -> same slug (=> same file)."""
    s = (topic or "untitled").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")      # anything non-alnum -> '-'
    s = re.sub(r"-{2,}", "-", s)                       # collapse repeats
    if not s:
        return "untitled"
    s = s[:maxlen]
    s = s.rsplit("-", 1)[0] if s.endswith("-") or "-" in s[maxlen - 8:] else s  # trim partial word
    return s.rstrip("-") or "untitled"


def final_path_for(topic: str):
    """Where the final article for a topic would live (used by the --reuse cache check)."""
    return OUTPUT_DIR / "final_articles" / f"{topic_slug(topic)}_final_article.md"


def save(stage: str, filename: str, content: str):
    """Save a stage's output to output/<stage>/<filename>. Returns the Path."""
    folder = OUTPUT_DIR / stage
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / filename
    path.write_text(content or "", encoding="utf-8")
    return path