from crewai import Crew, Task, Process
from config.logging_setup import get_logger
from config.settings import MAX_REVISIONS
from config.prompts import REVISE_TASK_DESC, RE_EDIT_TASK_DESC, WRITE_TASK_EXPECTED, EDIT_TASK_EXPECTED
from agents import writer, editor
from crew.crew_builder import build_crew
from utils.file_writer import save

log = get_logger("pipeline")
STAGES = ["research", "seo", "outline", "write", "edit"]
LABELS = ["1 TREND RESEARCHER", "2 SEO ANALYST", "3 STRATEGIST", "4 DRAFT WRITER", "5 EDITOR / QA"]


def _run_main(topic: str):
    crew = build_crew()
    result = crew.kickoff(inputs={"topic": topic})
    return {name: out.raw for name, out in zip(STAGES, result.tasks_output)}


def _build_revision_crew():
    revise = Task(description=REVISE_TASK_DESC, expected_output=WRITE_TASK_EXPECTED, agent=writer)
    re_edit = Task(description=RE_EDIT_TASK_DESC, expected_output=EDIT_TASK_EXPECTED,
                   agent=editor, context=[revise])
    return Crew(agents=[writer, editor], tasks=[revise, re_edit], process=Process.sequential, verbose=True), revise, re_edit


def run_pipeline(topic: str):
    log.info("Pipeline start | topic=%s", topic)
    print(f"\n🚀 AI Content Marketing Crew — topic: '{topic}'\n")

    outputs = _run_main(topic)

    # revision loop: if Editor says REVISION, send back to Writer (deterministic reject-and-redo)
    attempts = 0
    while "STATUS: REVISION" in (outputs["edit"] or "") and attempts < MAX_REVISIONS:
        attempts += 1
        log.info("Editor requested REVISION — loop %d/%d", attempts, MAX_REVISIONS)
        print(f"\n🔁 EDITOR REVISION #{attempts} → sending draft back to Writer...\n")
        rev_crew, _, _ = _build_revision_crew()
        rev_result = rev_crew.kickoff(inputs={
            "revision_notes": outputs["edit"],
            "previous_draft": outputs["write"],
            "outline_text":   outputs["outline"],
            "seo_text":       outputs["seo"],
        })
        outputs["write"] = rev_result.tasks_output[0].raw
        outputs["edit"]  = rev_result.tasks_output[1].raw

    # persist every stage to disk (so mentor can review files, not just terminal)
    save("research",       "research.md",       outputs["research"])
    save("seo",            "seo.md",            outputs["seo"])
    save("outlines",       "outline.md",        outputs["outline"])
    save("drafts",         "draft.md",          outputs["write"])
    final = outputs["edit"] if "STATUS: APPROVED" in (outputs["edit"] or "") else outputs["write"]
    save("final_articles", "final_article.md",  final)

    # print all stages
    for i, name in enumerate(STAGES):
        print("\n" + "=" * 64 + f"\n📄 {LABELS[i]}\n" + "=" * 64)
        print(outputs[name])

    log.info("Pipeline done | approved=%s | revisions=%d",
             "STATUS: APPROVED" in (outputs["edit"] or ""), attempts)
    print("\n✅ Saved to output/  →  final_articles/final_article.md")
    return outputs