import arxiv
from langchain.tools import tool

from app.tools.source_utils import normalize_academic_results


@tool
def search_academic(query: str) -> dict:
    """Search arXiv for relevant academic research papers.

    Returns paper titles, authors, abstracts, publication dates and URLs.
    """

    client = arxiv.Client()

    search = arxiv.Search(
        query=query,
        max_results=5,
        sort_by=arxiv.SortCriterion.Relevance
    )

    results = list(client.results(search))

    return {
        "query": query,
        "sources": normalize_academic_results(results, query=query)
    }