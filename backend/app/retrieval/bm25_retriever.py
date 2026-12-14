"""BM25 keyword retrieval over stored document chunks."""

import re
from typing import List
from rank_bm25 import BM25Okapi

from app.models.schemas import ChunkRecord
from app.retrieval.vector_store import ScoredChunk


def tokenize_for_bm25(text: str) -> List[str]:
    """Lowercase alphanumeric tokenization for BM25 matching."""
    return re.findall(r"[a-z0-9]+", text.lower())


def search_bm25(
    query: str,
    chunks: List[ChunkRecord],
    top_k: int = 5,
) -> List[ScoredChunk]:
    """Rank chunks with BM25Okapi and return the top_k results."""
    if not chunks:
        return []

    tokenized_corpus = [tokenize_for_bm25(c.text) for c in chunks]
    query_tokens = tokenize_for_bm25(query)
    if not query_tokens:
        return []

    bm25 = BM25Okapi(tokenized_corpus)
    raw_scores = bm25.get_scores(query_tokens)

    scored = [
        ScoredChunk(chunk=chunk, score=round(float(score), 4), method="bm25")
        for chunk, score in zip(chunks, raw_scores)
        if score > 0
    ]
    # On very small corpora (e.g., 2 chunks), BM25Okapi IDF can be 0 when df == N/2.
    # Fall back to normalized term-overlap count so matching keywords still rank.
    if not scored:
        q_set = set(query_tokens)
        for chunk, doc_tokens in zip(chunks, tokenized_corpus):
            overlap = sum(1 for t in doc_tokens if t in q_set)
            if overlap > 0:
                scored.append(
                    ScoredChunk(
                        chunk=chunk,
                        score=round(overlap / max(1, len(q_set)), 4),
                        method="bm25",
                    )
                )
    scored.sort(key=lambda item: item.score, reverse=True)
    return scored[:top_k]
