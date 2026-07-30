from .base import StageSpec
from agents import strategist
from config.prompts import OUTLINE_TASK_DESC, OUTLINE_TASK_EXPECTED

outline_stage = StageSpec(
    name="outline", agent=strategist,
    desc=OUTLINE_TASK_DESC, expected=OUTLINE_TASK_EXPECTED, upstream=["research", "seo"],
)