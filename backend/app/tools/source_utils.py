def normalize_tavily_results(results: dict) -> list[dict]:
    """Convert Tavily results into ARRA's common source format."""

    normalized_sources = []

    for result in results.get("results", []):
        normalized_sources.append({
            "title": result.get("title", "Untitled"),
            "url": result.get("url", ""),
            "source_type": "web",
            "source_metadata": {
                "score": result.get("score"),
                "content": result.get("content"),
                "query": results.get("query")
            }
        })

    return normalized_sources


def normalize_academic_results(results, query: str = None) -> list[dict]:
    """Convert arXiv papers into ARRA's common source format."""

    normalized_sources = []

    for paper in results:
        normalized_sources.append({
            "title": paper.title,
            "url": paper.entry_id,
            "source_type": "academic",
            "source_metadata": {
                "authors": [author.name for author in paper.authors],
                "abstract": paper.summary,
                "published": paper.published.isoformat(),
                "updated": paper.updated.isoformat(),
                "doi": paper.doi,
                "pdf_url": paper.pdf_url,
                "query": query
            }
        })

    return normalized_sources