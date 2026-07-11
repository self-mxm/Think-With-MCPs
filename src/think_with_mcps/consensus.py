from __future__ import annotations

import re
import difflib
from collections import Counter
from dataclasses import dataclass

from .web import SearchResult


@dataclass(slots=True)
class ConsensusAnswer:
    answer: str
    confidence: float
    supporting_sources: list[str]


def _normalize(text: str) -> str:
    # Remove punctuation and extra spaces, convert to lowercase
    normalized = re.sub(r"[^\w\s]", "", text.strip().lower())
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def choose_consensus(results: list[SearchResult], similarity_threshold: float = 0.7) -> ConsensusAnswer:
    if not results:
        return ConsensusAnswer(
            answer="No web sources were found.",
            confidence=0.0,
            supporting_sources=[],
        )

    # Group similar snippets
    buckets: list[list[SearchResult]] = []
    bucket_keys: list[str] = [] # Stores the normalized text of the first item in each bucket

    for result in results:
        normalized_snippet = _normalize(result.snippet or result.title)
        if not normalized_snippet:
            continue

        found_bucket = False
        for i, key in enumerate(bucket_keys):
            s = difflib.SequenceMatcher(None, key, normalized_snippet)
            if s.ratio() >= similarity_threshold:
                buckets[i].append(result)
                found_bucket = True
                break
        
        if not found_bucket:
            buckets.append([result])
            bucket_keys.append(normalized_snippet)

    if not buckets:
        return ConsensusAnswer(
            answer="No meaningful web sources were found after normalization.",
            confidence=0.0,
            supporting_sources=[],
        )

    # Find the largest bucket
    best_bucket = max(buckets, key=len)
    best_count = len(best_bucket)

    # Calculate confidence based on the size of the best bucket relative to total results
    confidence = best_count / len(results)

    # The answer is the snippet from the first result in the best bucket
    answer = best_bucket[0].snippet or best_bucket[0].title
    supporting_sources = sorted(list(set(item.url for item in best_bucket)))

    return ConsensusAnswer(
        answer=answer,
        confidence=round(confidence, 2),
        supporting_sources=supporting_sources,
    )
