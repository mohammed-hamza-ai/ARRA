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