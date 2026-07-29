from crewai import Crew
from agents import ALL_AGENTS, editor
from tasks import ALL_TASKS
from config.settings import PROCESS_TYPE
from crew.process import get_process

def build_crew():
    kwargs = dict(agents=ALL_AGENTS, tasks=ALL_TASKS, process=get_process(PROCESS_TYPE), verbose=True)
    if PROCESS_TYPE == "hierarchical":
        kwargs["manager_agent"] = editor     # Editor acts as manager in hierarchical mode
    return Crew(**kwargs)