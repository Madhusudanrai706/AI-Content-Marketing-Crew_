from crewai import Agent
from config.llm import llm
from config.prompts import STRATEGIST_ROLE, STRATEGIST_GOAL, STRATEGIST_BACKSTORY
from tools import ddg_search

strategist = Agent(
    role=STRATEGIST_ROLE, goal=STRATEGIST_GOAL, backstory=STRATEGIST_BACKSTORY,
    tools=[ddg_search], llm=llm, verbose=True, allow_delegation=False, max_iter=10,
)