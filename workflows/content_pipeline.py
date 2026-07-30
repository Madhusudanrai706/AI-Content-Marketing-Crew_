import re
from config.logging_setup import get_logger
from config.settings import MAX_EDITOR_LOOPS
from tasks import STAGES, STAGE_NAMES
from crew.crew_builder import run_stage
from utils.file_writer import save

log = get_logger("pipeline")
LABELS = {
    "research": "1 TREND RESEARCHER",
    "seo": "2 SEO ANALYST",
    "outline": "3 STRATEGIST",
    "write": "4 DRAFT WRITER",
    "edit": "5 EDITOR / QA",
}
ROUTE_ALIASES = {"GLOBAL": "write"}

def _spec(name):
    for s in STAGES:
        if s.name == name:
            return s
    raise ValueError(f"unknown stage {name}")

def _upstream_for(name, outputs):
    return {u: outputs.get(u, "") for u in _spec(name).upstream}

def _parse_status(text):
    t = (text or "").strip()
    m = re.search(r"STATUS:\s*(APPROVED|REVISION)", t, re.I)
    if m:
        return m.group(1).upper()
    return "REVISION" if re.search(r"ROUTE:\s*\w+", t) else "APPROVED"   # a ROUTE line => revision

def _parse_route(text):
    t = (text or "")
    m = re.search(r"ROUTE:\s*(RESEARCH|SEO|OUTLINE|WRITE|GLOBAL)", t, re.I)
    if m:
        route = ROUTE_ALIASES.get(m.group(1).upper(), m.group(1).lower())
        return route if route in STAGE_NAMES else "write"
    low = t.lower()   # fallback: infer from keywords in the notes
    if any(k in low for k in ["trending", "content gap", "source", "evidence", "angle", "momentum"]):
        return "research"
    if any(k in low for k in ["keyword", "search intent", "difficulty", "serp", "intent"]):
        return "seo"
    if any(k in low for k in ["outline", " h2", " h3", "heading", "skeleton", "structure", "section order"]):
        return "outline"
    return "write"

def _run_linear(topic):
    outputs = {}
    for spec in STAGES:
        log.info("RUN stage=%s", spec.name)
        outputs[spec.name] = run_stage(spec, _upstream_for(spec.name, outputs), topic=topic)
    return outputs

def _rerun_from(route, revision_notes, outputs, topic):
    idx = STAGE_NAMES.index(route)
    for spec in STAGES[idx:]:                       # failed stage + every downstream stage
        notes = revision_notes if spec.name == route else ""
        log.info("RERUN stage=%s notes=%s", spec.name, "yes" if notes else "no")
        outputs[spec.name] = run_stage(spec, _upstream_for(spec.name, outputs), topic=topic, notes=notes)
    return outputs

def run_pipeline(topic: str):
    log.info("Pipeline start | topic=%s", topic)
    print(f"\n🚀 AI Content Marketing Crew - topic: '{topic}'\n")

    outputs = _run_linear(topic)

    loops = 0
    while _parse_status(outputs["edit"]) == "REVISION" and loops < MAX_EDITOR_LOOPS:
        loops += 1
        route = _parse_route(outputs["edit"])
        log.info("Editor REVISION #%d -> route=%s", loops, route)
        print(f"\n🔁 EDITOR REVISION #{loops} -> routing back to [{route.upper()}] ...")
        outputs = _rerun_from(route, outputs["edit"], outputs, topic)

    approved = _parse_status(outputs["edit"]) == "APPROVED"
    if not approved:
        log.warning("Max editor loops (%d) reached without APPROVED - saving best draft + notes.", MAX_EDITOR_LOOPS)
        print(f"\n⚠️  Reached max revision loops ({MAX_EDITOR_LOOPS}) - saving best draft with editor notes.")

    # persist every stage (final only truly "final" when approved)
    save("research", "research.md", outputs["research"])
    save("seo", "seo.md", outputs["seo"])
    save("outlines", "outline.md", outputs["outline"])
    save("drafts", "draft.md", outputs["write"])
    save("final_articles", "editor_review.md", outputs["edit"])
    final = outputs["edit"] if approved else (
        "# ⚠️ UNRESOLVED - editor still had notes after max loops\n\n"
        + outputs["edit"] + "\n\n---\n\n# Last draft\n\n" + outputs["write"]
    )
    save("final_articles", "final_article.md", final)

    for spec in STAGES:
        print("\n" + "=" * 64 + f"\n📄 {LABELS[spec.name]}\n" + "=" * 64)
        print(outputs[spec.name])

    log.info("Pipeline done | approved=%s | loops=%d", approved, loops)
    print("\n✅ Saved to output/  ->  final_articles/final_article.md")
    return outputs