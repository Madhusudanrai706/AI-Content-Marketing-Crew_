from crewai import Task
from agents import strategist
from config.prompts import OUTLINE_TASK_DESC, OUTLINE_TASK_EXPECTED
from .research_task import research_task
from .seo_task import seo_task

outline_task = Task(description=OUTLINE_TASK_DESC, expected_output=OUTLINE_TASK_EXPECTED,
                    agent=strategist, context=[research_task, seo_task])