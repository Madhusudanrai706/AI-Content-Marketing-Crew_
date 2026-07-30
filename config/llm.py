from crewai import LLM
from config.settings import OPENROUTER_API_KEY, MODEL

llm = LLM(model=MODEL, api_key=OPENROUTER_API_KEY, temperature=0.3)
# Editor = HARD grader → low temp for consistent, strict PASS/FAIL decisions.
editor_llm = LLM(model=MODEL, api_key=OPENROUTER_API_KEY, temperature=0.1)