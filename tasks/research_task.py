from crewai import Task
from agents import trend_researcher
from config.prompts import TREND_TASK_DESC, TREND_TASK_EXPECTED

research_task = Task(description=TREND_TASK_DESC, expected_output=TREND_TASK_EXPECTED, agent=trend_researcher)