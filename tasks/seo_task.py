from crewai import Task
from agents import seo_analyst
from config.prompts import SEO_TASK_DESC, SEO_TASK_EXPECTED
from .research_task import research_task

seo_task = Task(description=SEO_TASK_DESC, expected_output=SEO_TASK_EXPECTED,
                agent=seo_analyst, context=[research_task])