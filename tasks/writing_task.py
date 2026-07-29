from crewai import Task
from agents import writer
from config.prompts import WRITE_TASK_DESC, WRITE_TASK_EXPECTED
from .research_task import research_task
from .seo_task import seo_task
from .outline_task import outline_task

write_task = Task(description=WRITE_TASK_DESC, expected_output=WRITE_TASK_EXPECTED,
                  agent=writer, context=[outline_task, seo_task, research_task])