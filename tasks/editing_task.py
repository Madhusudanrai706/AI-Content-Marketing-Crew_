from crewai import Task
from agents import editor
from config.prompts import EDIT_TASK_DESC, EDIT_TASK_EXPECTED
from .seo_task import seo_task
from .outline_task import outline_task
from .writing_task import write_task

edit_task = Task(description=EDIT_TASK_DESC, expected_output=EDIT_TASK_EXPECTED,
                 agent=editor, context=[write_task, outline_task, seo_task])