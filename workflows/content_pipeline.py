import re
from config.logging_setup import get_logger
from config.settings import MAX_EDITOR_LOOPS
from tasks import STAGES, STAGE_NAMES
from crew.crew_builder import run_stage
from utils.file_writer import save, topic_slug
from utils.validators import (parse_primary, parse_secondaries, check_objective,
                              format_objective_report, format_code_instructions)

log = get_logger("pipeline")
LABELS = {"research": "1 TREND RESEARCHER", "seo": "2 SEO ANALYST", "outline": "3 STRATEGIST",
          "write": "4 DRAFT WRITER", "edit": "5 EDITOR / QA"}
ROUTE_ALIASES = {"GLOBAL": "write"}
SOFT = {"C9", "C11"}
ESCALATE = {"write": "outline", "outline": "seo", "seo": "research", "research": "research"}


def _spec(name):
    for s in STAGES:
        if s.name == name:
            return s
    raise ValueError(f"unknown stage {name}")


def _upstream_for(name, outputs):
    return {u: outputs.get(u, "") for u in _spec(name).upstream}


def _with_objective(name, upstream, outputs):
    if name == "edit":
        obj = check_objective(outputs.get("write", ""),
                              parse_primary(outputs.get("seo", "")),
                              parse_secondaries(outputs.get("seo", "")))
        upstream = dict(upstream)
        upstream["__objective_report"] = format_objective_report(obj)
    return upstream


def _parse_status(text):
    t = (text or "").strip()
    m = re.search(r"STATUS:\s*(APPROVED|REVISION)", t, re.I)
    return m.group(1).upper() if m else ("REVISION" if re.search(r"ROUTE:\s*\w+", t) else "APPROVED")


def _parse_route(text):
    t = (text or "")
    m = re.search(r"ROUTE:\s*(RESEARCH|SEO|OUTLINE|WRITE|GLOBAL)", t, re.I)
    if m:
        r = ROUTE_ALIASES.get(m.group(1).upper(), m.group(1).lower())
        return r if r in STAGE_NAMES else "write"
    low = t.lower()
    if any(k in low for k in ["source", "evidence", "study", "naked", "[c8]", "according to", "iit", "data"]):
        return "research"
    if any(k in low for k in ["unnatural", "keyword", "intent", "serp", "for beginners", "mapping", "[c6]"]):
        return "seo"
    if any(k in low for k in ["outline", " h2", " h3", "heading", "skeleton", "structure", "unrelated heading"]):
        return "outline"
    return "write"


def _failed_codes(text):
    return sorted(set(re.findall(r"\[(C\d+)\]", text or "", re.I)), key=lambda c: int(c[1:]))


def _strip_status(text):
    return re.sub(r"(?m)^\s*(STATUS:.*|ROUTE:.*)\n?", "", text or "").strip()


def _run_linear(topic):
    outputs = {}
    for spec in STAGES:
        log.info("RUN stage=%s", spec.name)
        outputs[spec.name] = run_stage(spec, _with_objective(spec.name, _upstream_for(spec.name, outputs), outputs),
                                       topic=topic)
    return outputs


def _rerun_from(route, notes, outputs, topic):
    idx = STAGE_NAMES.index(route)
    for spec in STAGES[idx:]:
        stage_notes = notes if spec.name == route else ""
        log.info("RERUN stage=%s notes=%s", spec.name, "yes" if stage_notes else "no")
        outputs[spec.name] = run_stage(spec, _with_objective(spec.name, _upstream_for(spec.name, outputs), outputs),
                                       topic=topic, notes=stage_notes)
    return outputs


def run_pipeline(topic: str):
    log.info("Pipeline start | topic=%s", topic)
    print(f"\n🚀 AI Content Marketing Crew - topic: '{topic}'\n")

    slug = topic_slug(topic)                       # ⭐ same topic -> same slug -> same files
    print(f"📁 Topic slug: {slug}  (all outputs saved under this name)\n")

    outputs = _run_linear(topic)

    history, loops, stop = [], 0, ""
    while True:
        primary = parse_primary(outputs["seo"]); secs = parse_secondaries(outputs["seo"])
        obj = check_objective(outputs["write"], primary, secs)
        status = _parse_status(outputs["edit"])
        editor_codes = _failed_codes(outputs["edit"])
        hard_editor = set(editor_codes) - SOFT
        obj_fail = obj["failset"]

        need_loop = (status == "REVISION" and bool(hard_editor)) or bool(obj_fail)
        if not need_loop:
            break
        if loops >= MAX_EDITOR_LOOPS:
            stop = f"cap ({MAX_EDITOR_LOOPS})"; break

        if status == "REVISION" and hard_editor:
            route = _parse_route(outputs["edit"]); codes = set(editor_codes)
        else:
            route = "write"; codes = set()

        sig = (route, frozenset(codes) | obj_fail)
        if history and sig[1] == history[-1][1]:
            stop = "no-progress (same issues repeated)"; break
        if history and route == history[-1][0]:
            esc = ESCALATE[route]
            if esc == route:
                stop = "stuck at research"; break
            log.warning("Circuit-breaker: route %s repeated -> escalate to %s", route, esc); route = esc

        history.append(sig); loops += 1
        log.info("REVISION #%d -> route=%s editor=%s objective=%s", loops, route, sorted(codes), sorted(obj_fail))
        print(f"\n🔁 REVISION #{loops} -> [{route.upper()}]  (editor: {', '.join(sorted(codes)) or '-'} | "
              f"objective: {', '.join(sorted(obj_fail)) or '-'})")

        notes = format_code_instructions(obj)
        if status == "REVISION":
            notes = (notes + "\n\n" if notes else "") + outputs["edit"]
        outputs = _rerun_from(route, notes, outputs, topic)

    # ── double-gate publish decision ──
    primary = parse_primary(outputs["seo"]); secs = parse_secondaries(outputs["seo"])
    obj = check_objective(outputs["write"], primary, secs)
    status = _parse_status(outputs["edit"])
    editor_codes = _failed_codes(outputs["edit"])
    hard_editor = set(editor_codes) - SOFT
    obj_pass = (not obj["parse_ok"]) or (not obj["failset"])
    override_soft = (status == "REVISION" and not hard_editor and obj_pass)
    publish_ready = obj_pass and (status == "APPROVED" or override_soft)

    if publish_ready:
        if status == "APPROVED":
            final = outputs["edit"]
        else:
            final = outputs["write"] + "\n\n### Optional polish (not blocking)\n" + _strip_status(outputs["edit"])
        print("\n✅ PUBLISH-READY: objective checks PASS + editor semantic PASS.")
    else:
        final = (outputs["write"] or "") + "\n\n---\n## Outstanding before publishing\n" \
                + "### Objective (code-verified)\n" + (format_code_instructions(obj) or "none") \
                + "\n### Editor\n" + (outputs["edit"] or "")
        print(f"\n⚠️  Bounded stop ({stop or 'revision loop ended'}) - saved latest draft + outstanding notes "
              f"(objective fail={sorted(obj['failset'])}, hard editor={sorted(hard_editor)}). No infinite loop occurred.")

    # ── save EVERY stage under the topic slug (same topic overwrites, new topic = new file) ──
    paths = [
        save("research",       f"{slug}_research.md",       outputs["research"]),
        save("seo",            f"{slug}_seo.md",            outputs["seo"]),
        save("outlines",       f"{slug}_outline.md",        outputs["outline"]),
        save("drafts",         f"{slug}_draft.md",          outputs["write"]),
        save("final_articles", f"{slug}_editor_review.md",  outputs["edit"]),
        save("final_articles", f"{slug}_final_article.md",  final),
    ]

    for spec in STAGES:
        print("\n" + "=" * 64 + f"\n📄 {LABELS[spec.name]}\n" + "=" * 64)
        print(outputs[spec.name])

    print(f"\n📁 Saved {len(paths)} files under slug '{slug}':")
    for p in paths:
        print(f"   -> {p}")
    log.info("Pipeline done | publish_ready=%s | loops=%d | stop=%s | slug=%s", publish_ready, loops, stop, slug)
    return outputs