from langchain.tools import tool
from langchain_tavily import TavilySearch

from app.core.config import settings
from app.tools.source_utils import normalize_tavily_results


web_search_tool = TavilySearch(
    max_results=5,
    topic="general",
    tavily_api_key=settings.TAVILY_API_KEY
)


@tool
def search_web(query: str) -> dict:
    """Search the web for information relevant to the user's query.
    
    Returns normalized web sources containing titles, URLs, and content.
    """

    results = web_search_tool.invoke({"query": query})

    return {
        "query": query,
        "sources": normalize_tavily_results(results)
    }