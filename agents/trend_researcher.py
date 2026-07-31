from crewai import Agent
from config.llm import trend_llm
from config.prompts import TREND_ROLE, TREND_GOAL, TREND_BACKSTORY
from tools import ddg_search, news_search, social_listening, web_article_reader

trend_researcher = Agent(
    role=TREND_ROLE, goal=TREND_GOAL, backstory=TREND_BACKSTORY,
    tools=[ddg_search, news_search, social_listening, web_article_reader],
    llm=trend_llm, verbose=True, allow_delegation=False, max_iter=12,
)