"""Deterministic objective checks. CODE verifies placement/meta/citations so the
LLM editor never loops on hallucinated objective failures. All functions are pure
and DEFENSIVE: if something can't be parsed we SKIP (never false-fail / never crash)."""
import re

STOP = {"the", "a", "an", "of", "and", "to", "in", "is", "on", "for", "with", "as",
        "by", "its", "it", "that", "this", "are", "be", "or", "at", "from"}
JUNK = {"impact", "impacts", "benefits", "benefit", "concerns", "concern", "examples",
        "example", "trends", "trend", "guide", "tutorial", "tutorials", "strategy",
        "strategies", "templates", "template", "meaning", "definition", "overview",
        "for", "beginners", "small", "business"}
CTA_WORDS = ("read", "learn", "discover", "explore", "get", "find", "see", "check",
             "try", "download", "sign", "start", "today", "now", "guide", "tips")


def _norm(s: str):
    return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split()


def _core(keyword: str):
    toks = _norm(keyword)
    c = [t for t in toks if t not in STOP and t not in JUNK]
    if len(c) < 2:
        c = [t for t in toks if t not in STOP]
    return c or toks


def _contains(text: str, core) -> bool:
    tset = set(_norm(text))
    return bool(core) and all(w in tset for w in core)


def parse_primary(seo_text: str) -> str:
    m = re.search(r"\*\*Keyword:\*\*\s*([^\n|]+)", seo_text or "")
    return m.group(1).strip().strip("*").strip() if m else ""


def parse_secondaries(seo_text: str):
    out = []
    for line in (seo_text or "").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        first = cells[0].strip().strip("*").strip()
        low = first.lower()
        if not first or low in {"keyword", "-", ""} or set(first) <= {"-", " ", ":"}:
            continue
        if low.startswith("-"):
            continue
        out.append(first)
    return out


def _h1(draft: str) -> str:
    m = re.search(r"(?m)^#\s+(?!#)(.+)", draft or "")
    return m.group(1).strip() if m else ""


def _intro(draft: str) -> str:
    m = re.search(r"(?m)^#\s+(?!#).+\n+(.*?)(?:\n##|\n\n)", (draft or ""), re.S)
    return (m.group(1).strip() if m else "")[:1200]


def _meta(draft: str, label: str) -> str:
    m = re.search(r"\*\*" + label + r":\*\*\s*([^\n]+)", draft or "", re.I)
    return m.group(1).strip() if m else ""


def _cite_advisory(draft: str):
    """Numbers that look like claims but lack an inline [Source:] nearby -> advisory list."""
    # skip the meta header block (first 4 lines) to avoid flagging meta numbers
    body = "\n".join((draft or "").splitlines()[4:])
    pat = re.compile(r"(?<!\w)(\d{1,3}(?:[.,]\d+)?)\s*(%|percent|kmpl|mpg|km\b|°C|degrees?|crore|lakh|million|billion|₹|rs\.?|USD|\$)")
    adv = []
    for m in pat.finditer(body):
        num = m.group(1).replace(",", "").replace(".", "")
        if re.fullmatch(r"(19|20)\d{2}", m.group(1)):   # skip years
            continue
        window = body[m.start():m.start() + 160]
        if "[source:" not in window.lower():
            snip = body[m.start():m.start() + 45].replace("\n", " ").strip()
            adv.append(f"'{snip}...'")
        if len(adv) >= 6:
            break
    return adv


def check_objective(draft: str, primary: str, secondaries):
    """Returns an objective report dict. parse_ok False => placement checks SKIPPED (defensive)."""
    res = dict(o1=True, o2=True, o3=True, o4=True, o3d="", o4d="", h1="",
               primary_core=[], cite_advisory=[], parse_ok=bool(primary), failset=set())
    res["cite_advisory"] = _cite_advisory(draft)
    if not primary:
        return res
    core = _core(primary)
    res["primary_core"] = core
    h1 = _h1(draft); intro = _intro(draft)
    res["h1"] = h1
    mt = _meta(draft, "Meta title"); md = _meta(draft, "Meta description")

    res["o1"] = _contains(h1, core)
    res["o2"] = _contains(intro, core)
    res["o3"] = bool(mt) and 40 <= len(mt) <= 70 and _contains(mt, core)
    res["o3d"] = "" if res["o3"] else (f"meta title missing/bad (len={len(mt)}, has_core={_contains(mt, core)})")
    res["o4"] = bool(md) and 120 <= len(md) <= 170 and _contains(md, core)
    res["o4d"] = "" if res["o4"] else (f"meta description missing/bad (len={len(md)}, has_core={_contains(md, core)})")

    res["failset"] = {f"O{i}" for i, v in [(1, res["o1"]), (2, res["o2"]), (3, res["o3"]), (4, res["o4"])] if not v}
    return res


def format_objective_report(obj: dict) -> str:
    L = ["## OBJECTIVE REPORT (computed by CODE - 100% reliable). TRUST it: NEVER issue a revision "
         "for an item marked PASS, and never re-verify these yourself - the code already did."]
    if not obj["parse_ok"]:
        L.append("- (primary keyword not parseable from the SEO plan this round -> objective placement "
                 "checks SKIPPED; rely on your semantic review only.)")
    else:
        L.append(f"- O1 primary-in-H1: {'PASS' if obj['o1'] else 'FAIL'} | core={obj['primary_core']} | H1={obj['h1']!r}")
        L.append(f"- O2 primary-in-intro: {'PASS' if obj['o2'] else 'FAIL'} | core={obj['primary_core']}")
        L.append(f"- O3 meta-title (40-70 chars + core): {'PASS' if obj['o3'] else 'FAIL'} {obj['o3d']}")
        L.append(f"- O4 meta-description (120-170 chars + core): {'PASS' if obj['o4'] else 'FAIL'} {obj['o4d']}")
    L.append(f"- O-CITE advisory (claim-like numbers without inline [Source:] - inspect, then cite or soften; "
             f"ADVISORY only, not auto-blocking): {obj['cite_advisory'] or 'none'}")
    return "\n".join(L)


def format_code_instructions(obj: dict) -> str:
    out = []
    if obj["parse_ok"]:
        if not obj["o1"]:
            out.append(f"- [O1] Put the primary keyword's core words {obj['primary_core']} into the H1 (add words for fluency if needed).")
        if not obj["o2"]:
            out.append(f"- [O2] Put the primary keyword's core words {obj['primary_core']} into the FIRST paragraph.")
        if not obj["o3"]:
            out.append(f"- [O3] Add/fix the **Meta title:** line (40-70 chars, primary core near front). {obj['o3d']}")
        if not obj["o4"]:
            out.append(f"- [O4] Add/fix the **Meta description:** line (120-170 chars, includes primary core). {obj['o4d']}")
    if obj["cite_advisory"]:
        out.append("- [O-CITE] For each, add an inline **[Source: ...]** right after the figure, or soften the number "
                   "('reports suggest' / 'may'): " + " | ".join(obj["cite_advisory"]))
    if not out:
        return ""
    return "## CODE-VERIFIED FIXES (objective ground truth - fix these EXACTLY; they override default wording):\n" + "\n".join(out)