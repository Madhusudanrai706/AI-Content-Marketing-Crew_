"""Per-stage CrewAI invocation.

Why not one big Crew with context= chaining? Because the Editor feedback loop must
RE-RUN a single failing stage (then cascade downstream) with revision notes injected.
CrewAI context= models one forward pass only, so control flow lives in the orchestrator
(workflows/content_pipeline.py) and each stage runs here as a fresh 1-task Crew.
"""
from crewai import Crew, Task
from crew.process import get_process
from tasks.base import StageSpec


def _format_upstream(upstream: dict) -> str:
    if not upstream:
        return "(first stage - no upstream context yet)"
    return "\n\n".join(f"[{k}]\n{v}" for k, v in upstream.items())


def run_stage(spec: StageSpec, upstream: dict, topic: str, notes: str = "", verbose: bool = True) -> str:
    upstream_block = _format_upstream(upstream)
    # NOTE: we build the template with placeholders; CrewAI fills them from `inputs` at kickoff.
    # The VALUES (upstream_block / notes) may contain braces safely because values are not re-formatted.
    description = (
        spec.desc
        + "\n\n--- UPSTREAM CONTEXT (outputs of earlier stages - read carefully) ---\n{upstream_block}"
        + "\n\n--- EXTRA INSTRUCTIONS / REVISION NOTES (if NOT empty these are MANDATORY: address every numbered [Cx] item, they override defaults) ---\n{notes}"
    )
    task = Task(description=description, expected_output=spec.expected, agent=spec.agent)
    crew = Crew(agents=[spec.agent], tasks=[task], process=get_process("sequential"), verbose=verbose)
    result = crew.kickoff(inputs={"topic": topic, "upstream_block": upstream_block, "notes": notes})
    try:
        return result.tasks_output[0].raw
    except Exception:
        return str(result)