"""Information Retrieval and RAG evaluation metrics."""

import re
from typing import Iterable, List, Sequence, Set, Tuple

PageKey = Tuple[str, int]  # (paper_id, page_number)


def precision_at_k(
    retrieved: Sequence[PageKey],
    relevant: Set[PageKey],
    k: int,
) -> float:
    """Fraction of top-k retrieved items that match a relevant (paper_id, page) pair."""
    if k <= 0 or not retrieved:
        return 0.0
    top = retrieved[:k]
    hits = sum(1 for item in top if item in relevant)
    return round(hits / len(top), 4)


def recall_at_k(
    retrieved: Sequence[PageKey],
    relevant: Set[PageKey],
    k: int,
) -> float:
    """Fraction of relevant (paper_id, page) pairs present in the top-k unique hits."""
    if not relevant or k <= 0:
        return 0.0
    top_unique = set(retrieved[:k])
    hits = len(top_unique & relevant)
    return round(hits / len(relevant), 4)


def reciprocal_rank(
    retrieved: Sequence[PageKey],
    relevant: Set[PageKey],
) -> float:
    """1 / rank (1-indexed) of the first relevant item, or 0.0 if none found."""
    for rank, item in enumerate(retrieved, start=1):
        if item in relevant:
            return round(1.0 / rank, 4)
    return 0.0


def mean_metric(values: Iterable[float]) -> float:
    vals = list(values)
    return round(sum(vals) / len(vals), 4) if vals else 0.0


def token_overlap_faithfulness(answer: str, contexts: List[str]) -> float:
    """Compute lexical grounding ratio of content words in answer supported by contexts."""
    stopwords = {
        "the", "a", "an", "is", "are", "was", "were", "in", "on", "of", "to",
        "and", "or", "for", "with", "that", "this", "it", "as", "by", "from",
    }
    ans_tokens = [
        t for t in re.findall(r"[a-z0-9]+", answer.lower()) if t not in stopwords and len(t) > 2
    ]
    if not ans_tokens:
        return 0.0
    ctx_vocab = set(re.findall(r"[a-z0-9]+", " ".join(contexts).lower()))
    supported = sum(1 for t in ans_tokens if t in ctx_vocab)
    return round(supported / len(ans_tokens), 4)
