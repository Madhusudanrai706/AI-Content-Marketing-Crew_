from crewai import Process

# NOTE on process choice:
#  - SEQUENTIAL (default) + context chaining = deterministic, reproducible, publish-ready on first run.
#  - HIERARCHICAL = a manager LLM decides task order itself (less predictable, token-heavy).
#  The spec's "Editor can send back to Writer" intent is satisfied DETERMINISTICALLY by the
#  revision loop in workflows/content_pipeline.py — which is more reliable than native hierarchical.
def get_process(process_type: str) -> Process:
    return Process.hierarchical if process_type == "hierarchical" else Process.sequential