from .base import StageSpec
from agents import trend_researcher
from config.prompts import TREND_TASK_DESC, TREND_TASK_EXPECTED

research_stage = StageSpec(
    name="research", agent=trend_researcher,
    desc=TREND_TASK_DESC, expected=TREND_TASK_EXPECTED, upstream=[],
)