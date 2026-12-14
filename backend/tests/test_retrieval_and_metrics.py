"""Unit tests for IR evaluation metrics, BM25, and Reciprocal Rank Fusion."""

from app.evaluation.metrics import (
    precision_at_k,
    reciprocal_rank,
    recall_at_k,
    token_overlap_faithfulness,
)
from app.models.schemas import ChunkRecord
from app.retrieval.bm25_retriever import search_bm25
from app.retrieval.hybrid_retriever import reciprocal_rank_fusion
from app.retrieval.vector_store import ScoredChunk


def test_ir_metrics():
    retrieved = [("p1", 2), ("p1", 1), ("p2", 3)]
    relevant = {("p1", 2), ("p1", 4)}
    assert precision_at_k(retrieved, relevant, k=2) == 0.5
    assert recall_at_k(retrieved, relevant, k=3) == 0.5
    assert reciprocal_rank(retrieved, relevant) == 1.0
    assert reciprocal_rank([("p2", 1), ("p1", 4)], relevant) == 0.5


def test_faithfulness_overlap():
    score = token_overlap_faithfulness(
        "SciFact and PubMedQA were evaluated.",
        ["We evaluate on SciFact and PubMedQA datasets."],
    )
    assert score > 0.6


def test_bm25_and_rrf():
    c1 = ChunkRecord(
        chunk_id="c1",
        doc_id="d1",
        filename="a.pdf",
        page_number=1,
        chunk_index=0,
        token_count=10,
        text="Reciprocal Rank Fusion combines FAISS and BM25 rankings.",
    )
    c2 = ChunkRecord(
        chunk_id="c2",
        doc_id="d1",
        filename="a.pdf",
        page_number=2,
        chunk_index=1,
        token_count=10,
        text="Differential privacy uses DP-SGD with epsilon 3.0.",
    )
    bm25_hits = search_bm25("Reciprocal Rank Fusion", [c1, c2], top_k=2)
    assert len(bm25_hits) == 1
    assert bm25_hits[0].chunk.chunk_id == "c1"

    dense_hits = [ScoredChunk(chunk=c2, score=0.4, method="dense"), ScoredChunk(chunk=c1, score=0.39, method="dense")]
    fused = reciprocal_rank_fusion(dense_hits, bm25_hits, top_k=2)
    assert len(fused) == 2
    assert fused[0].chunk.chunk_id == "c1"
