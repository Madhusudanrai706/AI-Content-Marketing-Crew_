from .base import StageSpec
from agents import editor
from config.prompts import EDIT_TASK_DESC, EDIT_TASK_EXPECTED

edit_stage = StageSpec(
    name="edit", agent=editor,
    desc=EDIT_TASK_DESC, expected=EDIT_TASK_EXPECTED, upstream=["research", "seo", "outline", "write"],
)