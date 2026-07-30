from .base import StageSpec
from agents import writer
from config.prompts import WRITE_TASK_DESC, WRITE_TASK_EXPECTED

write_stage = StageSpec(
    name="write", agent=writer,
    desc=WRITE_TASK_DESC, expected=WRITE_TASK_EXPECTED, upstream=["research", "seo", "outline"],
)