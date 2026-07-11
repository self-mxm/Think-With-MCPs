from __future__ import annotations

from dataclasses import dataclass

from duckduckgo_search import DDGS


@dataclass(slots=True)
class SearchResult:
    title: str
    snippet: str
    url: str


class WebRetriever:
    """Web retriever using duckduckgo-search for more comprehensive results."""

    async def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        results: list[SearchResult] = []
        ddgs = DDGS()
        ddgs_results = ddgs.text(keywords=query, max_results=max_results)
        for r in ddgs_results:
            results.append(SearchResult(
                title=r.get("title", ""),
                snippet=r.get("body", ""),
                url=r.get("href", ""),
            ))
        return results
