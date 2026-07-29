from .web_search_tool import ddg_search
from .news_tool import news_search
from .social_tool import social_listening
from .scraper_tool import web_article_reader
from .keyword_tool import keyword_suggestions, serp_analysis

ALL_TOOLS = [ddg_search, news_search, social_listening, web_article_reader, keyword_suggestions, serp_analysis]