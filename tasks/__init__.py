from .research_task import research_stage
from .seo_task import seo_stage
from .outline_task import outline_stage
from .writing_task import write_stage
from .editing_task import edit_stage

STAGES = [research_stage, seo_stage, outline_stage, write_stage, edit_stage]
STAGE_NAMES = [s.name for s in STAGES]