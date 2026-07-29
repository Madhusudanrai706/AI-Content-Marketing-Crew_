from crewai import Agent
from config.llm import llm
from config.prompts import WRITER_ROLE, WRITER_GOAL, WRITER_BACKSTORY
from tools import web_article_reader

writer = Agent(
    role=WRITER_ROLE, goal=WRITER_GOAL, backstory=WRITER_BACKSTORY,
    tools=[web_article_reader], llm=llm, verbose=True, allow_delegation=False, max_iter=10,
)