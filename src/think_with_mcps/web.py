from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.parse import quote_plus
from urllib.request import Request, urlopen


@dataclass(slots=True)
class SearchResult:
    title: str
    snippet: str
    url: str


class WebRetriever:
    """Minimal web retriever without AI APIs."""

    DDG_ENDPOINT = "https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"

    def search(self, query: str, max_results: int = 5) -> list[SearchResult]:
        endpoint = self.DDG_ENDPOINT.format(query=quote_plus(query))
        request = Request(endpoint, headers={"User-Agent": "think-with-mcps/0.1"})
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))

        results: list[SearchResult] = []

        abstract = payload.get("AbstractText")
        abstract_url = payload.get("AbstractURL")
        heading = payload.get("Heading") or "DuckDuckGo Instant Answer"
        if abstract and abstract_url:
            results.append(SearchResult(title=heading, snippet=abstract, url=abstract_url))

        for topic in payload.get("RelatedTopics", []):
            if len(results) >= max_results:
                break
            if isinstance(topic, dict) and "Text" in topic and "FirstURL" in topic:
                text = topic["Text"]
                results.append(SearchResult(title=text.split(" - ")[0], snippet=text, url=topic["FirstURL"]))

            for nested in topic.get("Topics", []) if isinstance(topic, dict) else []:
                if len(results) >= max_results:
                    break
                if "Text" in nested and "FirstURL" in nested:
                    text = nested["Text"]
                    results.append(SearchResult(title=text.split(" - ")[0], snippet=text, url=nested["FirstURL"]))

        return results[:max_results]
