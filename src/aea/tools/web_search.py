from __future__ import annotations

from typing import Any


def tavily_search(query: str, *, api_key: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Minimal Tavily wrapper (no LangChain required for basic use).

    Returns list of dicts with keys like: title, url, content.
    """
    import requests

    resp = requests.post(
        "https://api.tavily.com/search",
        json={
            "api_key": api_key,
            "query": query,
            "max_results": max_results,
            "include_answer": False,
            "include_raw_content": False,
        },
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("results", [])
