"""Hybrid retrieval (Dense + BM25 via Reciprocal Rank Fusion) and optional reranking."""

import os
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from functools import lru_cache
from typing import Dict, List, Optional
from sentence_transformers import CrossEncoder

from app.core.config import settings
from app.models.schemas import ChunkRecord, RetrievalMode
from app.retrieval.bm25_retriever import search_bm25, tokenize_for_bm25
from app.retrieval.vector_store import FaissDocumentStore, ScoredChunk


@lru_cache(maxsize=1)
def _load_cross_encoder(model_name: str) -> CrossEncoder:
    return CrossEncoder(model_name, device="cpu")


def reciprocal_rank_fusion(
    dense_results: List[ScoredChunk],
    bm25_results: List[ScoredChunk],
    top_k: int,
    rrf_k: int = 60,
) -> List[ScoredChunk]:
    """Fuse dense and sparse rankings using Reciprocal Rank Fusion (RRF)."""
    scores: Dict[str, float] = {}
    chunks_by_id: Dict[str, ChunkRecord] = {}

    for rank, item in enumerate(dense_results, start=1):
        cid = item.chunk.chunk_id
        chunks_by_id[cid] = item.chunk
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (rrf_k + rank)

    for rank, item in enumerate(bm25_results, start=1):
        cid = item.chunk.chunk_id
        chunks_by_id[cid] = item.chunk
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (rrf_k + rank)

    ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)
    return [
        ScoredChunk(
            chunk=chunks_by_id[cid],
            score=round(score, 4),
            method="hybrid",
        )
        for cid, score in ranked[:top_k]
    ]


def rerank_candidates(
    query: str,
    candidates: List[ScoredChunk],
    top_k: int,
    reranker_model: str,
) -> List[ScoredChunk]:
    """Rerank candidate chunks using a CrossEncoder, with lexical overlap fallback."""
    if not candidates:
        return []
    try:
        model = _load_cross_encoder(reranker_model)
        pairs = [(query, c.chunk.text) for c in candidates]
        ce_scores = model.predict(pairs)
        reranked = [
            ScoredChunk(
                chunk=item.chunk,
                score=round(float(score), 4),
                method="hybrid_rerank",
            )
            for item, score in zip(candidates, ce_scores)
        ]
        reranked.sort(key=lambda item: item.score, reverse=True)
        return reranked[:top_k]
    except Exception:
        # Graceful CPU fallback: combine RRF score with exact query-term coverage
        q_tokens = set(tokenize_for_bm25(query))
        rescored: List[ScoredChunk] = []
        for item in candidates:
            c_tokens = set(tokenize_for_bm25(item.chunk.text))
            overlap = len(q_tokens & c_tokens) / max(1, len(q_tokens))
            combined = item.score + 0.5 * overlap
            rescored.append(
                ScoredChunk(
                    chunk=item.chunk,
                    score=round(combined, 4),
                    method="hybrid_rerank_lexical_fallback",
                )
            )
        rescored.sort(key=lambda item: item.score, reverse=True)
        return rescored[:top_k]


def retrieve_relevant_chunks(
    store: FaissDocumentStore,
    query: str,
    embedding_model: str,
    doc_ids: Optional[List[str]] = None,
    top_k: int = 5,
    mode: RetrievalMode = "hybrid",
) -> List[ScoredChunk]:
    """Unified retrieval entrypoint supporting dense, bm25, hybrid, and hybrid_rerank."""
    if mode == "dense":
        return store.search_dense(
            query=query,
            model_name=embedding_model,
            doc_ids=doc_ids,
            top_k=top_k,
        )

    chunks = store.load_all_chunks(doc_ids=doc_ids)
    if mode == "bm25":
        return search_bm25(query=query, chunks=chunks, top_k=top_k)

    candidate_k = max(top_k * 2, 10)
    dense_results = store.search_dense(
        query=query,
        model_name=embedding_model,
        doc_ids=doc_ids,
        top_k=candidate_k,
    )
    bm25_results = search_bm25(query=query, chunks=chunks, top_k=candidate_k)
    fused = reciprocal_rank_fusion(
        dense_results=dense_results,
        bm25_results=bm25_results,
        top_k=candidate_k if mode == "hybrid_rerank" else top_k,
    )

    if mode == "hybrid_rerank":
        return rerank_candidates(
            query=query,
            candidates=fused,
            top_k=top_k,
            reranker_model=settings.RERANKER_MODEL,
        )
    return fused
