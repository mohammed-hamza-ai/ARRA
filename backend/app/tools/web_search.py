from langchain_tavily import TavilySearch

from app.core.config import settings
from app.tools.source_utils import normalize_tavily_results


web_search_tool = TavilySearch(
    max_results=5,
    topic="general",
    tavily_api_key=settings.TAVILY_API_KEY
)


def search_web(query: str) -> dict:
    """Search the web and return normalized sources."""

    results = web_search_tool.invoke({"query": query})

    return {
        "query": query,
        "sources": normalize_tavily_results(results)
    }