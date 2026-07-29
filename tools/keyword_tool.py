from urllib.parse import urlparse
from duckduckgo_search import DDGS
from crewai.tools import tool
from config.constants import AUTHORITY_DOMAINS, TXN_WORDS

@tool("keyword_suggestions")
def keyword_suggestions(seed: str) -> str:
    """Keyword research: primary + long-tail ideas for a seed (no API key)."""
    ideas = set()
    try:
        for s in DDGS().suggestions(seed) or []:
            p = s.get("phrase") or s.get("text") or ""
            if p:
                ideas.add(p.strip())
    except Exception:
        pass
    mods = ["what is","how to","guide","examples","tools","software","best","top","vs",
            "for beginners","for small business","price","pricing","review","free",
            "benefits","trends","strategy","templates","case study"]
    for m in mods:
        ideas.add(f"{m} {seed}".strip()); ideas.add(f"{seed} {m}".strip())
    return "\n".join(f"- {k}" for k in sorted(i for i in ideas if i)[:30]) or "No ideas."

@tool("serp_analysis")
def serp_analysis(keyword: str) -> str:
    """Analyse live SERP: top domains + authority count + transactional signals (to judge intent & difficulty)."""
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
        if any(w in (x.get("title","") + " " + x.get("body","")).lower() for w in TXN_WORDS):
            txn += 1
        lines.append(f"{i}. [{host}] {x.get('title','')}\n     {x.get('body','')[:140]}")
    return (f"--- SERP '{keyword}' --- scanned {len(r)} | authority domains {auth} (high=>HARD) | "
            f"transactional signals {txn} (high=>transactional)\n" + "\n".join(lines))