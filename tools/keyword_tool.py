from urllib.parse import urlparse
from duckduckgo_search import DDGS
from crewai.tools import tool
from config.constants import AUTHORITY_DOMAINS, TXN_WORDS

NATURAL_PREFIXES = [
    "what is", "how to", "is", "best", "top", "cheap",
    "review", "price", "benefits of", "problems with", "vs",
]
MAX_KEYWORD_WORDS = 4
PHRASE_JUNK = ["for beginners", "for small business", "for dummies", "for students",
               "step by step", "in india 2026", "in 2026", "in 2025", "in 2024"]
SUFFIX_JUNK = {"impact", "impacts", "benefits", "benefit", "concerns", "concern",
               "examples", "example", "trends", "trend", "guide", "tutorial",
               "tutorials", "strategy", "strategies", "templates", "template",
               "meaning", "definition", "overview"}


def _clean(ideas):
    out, seen = [], set()
    for i in ideas:
        i = " ".join(i.split()).strip().lower()
        for ph in PHRASE_JUNK:                       # strip junk phrases anywhere
            i = i.replace(ph, " ")
        i = " ".join(i.split())
        toks = i.split()
        while toks and toks[-1] in SUFFIX_JUNK:      # strip trailing junk words
            toks.pop()
        i = " ".join(toks)
        if not i or i in seen or len(i.split()) > MAX_KEYWORD_WORDS or len(i.split()) < 2:
            continue
        seen.add(i); out.append(i)
    return out


@tool("keyword_suggestions")
def keyword_suggestions(seed: str) -> str:
    """Keyword research: returns ONLY short, natural, writeable phrases (junk stripped at source)."""
    seed = " ".join(seed.split()).strip()
    ideas = set()
    try:
        for s in DDGS().suggestions(seed) or []:
            p = s.get("phrase") or s.get("text") or ""
            if p:
                ideas.add(p.strip())
    except Exception:
        pass
    for m in NATURAL_PREFIXES:
        ideas.add(f"{m} {seed}")
    ideas = _clean(ideas)
    return "\n".join(f"- {k}" for k in ideas[:25]) or f"- {seed.lower()}"


@tool("serp_analysis")
def serp_analysis(keyword: str) -> str:
    """Analyse live SERP: top domains + authority count + transactional signals (intent & difficulty)."""
    try:
        r = list(DDGS().text(keyword, max_results=8))
    except Exception as e:
        return f"SERP error: {e}"
    if not r:
        return f"No SERP for: {keyword}"
    lines, auth, txn = [], 0, 0
    for i, x in enumerate(r, 1):
        host = urlparse(x.get("href", "")).netloc.lower().replace("www.", "")
        if any(a in host for a in AUTHORITY_DOMAINS):
            auth += 1
        if any(w in (x.get("title", "") + " " + x.get("body", "")).lower() for w in TXN_WORDS):
            txn += 1
        lines.append(f"{i}. [{host}] {x.get('title','')}\n     {x.get('body','')[:140]}")
    return (f"--- SERP '{keyword}' --- scanned {len(r)} | authority domains {auth} (high=>HARD) | "
            f"transactional signals {txn} (high=>transactional)\n" + "\n".join(lines))