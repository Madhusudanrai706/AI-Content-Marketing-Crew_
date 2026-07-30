from crewai import Agent
from config.llm import editor_llm
from config.prompts import EDITOR_ROLE, EDITOR_GOAL, EDITOR_BACKSTORY
from tools import ddg_search, web_article_reader

editor = Agent(
    role=EDITOR_ROLE, goal=EDITOR_GOAL, backstory=EDITOR_BACKSTORY,
    tools=[ddg_search, web_article_reader],
    llm=editor_llm, verbose=True, allow_delegation=False, max_iter=10,
)