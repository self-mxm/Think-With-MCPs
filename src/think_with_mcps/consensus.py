from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from .web import SearchResult


@dataclass(slots=True)
class ConsensusAnswer:
    answer: str
    confidence: float
    supporting_sources: list[str]


def _normalize(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text.strip().lower())
    return normalized[:220]


def choose_consensus(results: list[SearchResult]) -> ConsensusAnswer:
    if not results:
        return ConsensusAnswer(
            answer="No web sources were found.",
            confidence=0.0,
            supporting_sources=[],
        )

    buckets: dict[str, list[SearchResult]] = {}
    for result in results:
        key = _normalize(result.snippet or result.title)
        buckets.setdefault(key, []).append(result)

    counts = Counter({key: len(items) for key, items in buckets.items()})
    best_key, best_count = counts.most_common(1)[0]
    supporters = buckets[best_key]
    confidence = best_count / len(results)
    answer = supporters[0].snippet or supporters[0].title
    return ConsensusAnswer(
        answer=answer,
        confidence=round(confidence, 2),
        supporting_sources=[item.url for item in supporters],
    )
