from .base import StageSpec
from agents import seo_analyst
from config.prompts import SEO_TASK_DESC, SEO_TASK_EXPECTED

seo_stage = StageSpec(
    name="seo", agent=seo_analyst,
    desc=SEO_TASK_DESC, expected=SEO_TASK_EXPECTED, upstream=["research"],
)