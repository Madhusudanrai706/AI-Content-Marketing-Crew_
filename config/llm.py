from crewai import LLM
from config.settings import OPENROUTER_API_KEY, MODEL

llm = LLM(model=MODEL, api_key=OPENROUTER_API_KEY, temperature=0.3)