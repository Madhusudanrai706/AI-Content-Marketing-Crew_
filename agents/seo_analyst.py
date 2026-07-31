from crewai import Agent
from config.llm import seo_llm
from config.prompts import SEO_ROLE, SEO_GOAL, SEO_BACKSTORY
from tools import keyword_suggestions, serp_analysis, ddg_search

seo_analyst = Agent(
    role=SEO_ROLE, goal=SEO_GOAL, backstory=SEO_BACKSTORY,
    tools=[keyword_suggestions, serp_analysis, ddg_search],
    llm=seo_llm, verbose=True, allow_delegation=False, max_iter=12,
)