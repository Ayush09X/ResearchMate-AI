"""Multi-paper comparison service with per-paper evidence citations."""

from typing import Dict, List

from app.core.config import settings
from app.generation.llm_client import generate_text, is_llm_configured
from app.generation.rag_pipeline import RAG_SYSTEM_PROMPT, _build_context_block, _to_citations
from app.models.schemas import (
    Citation,
    ComparisonDimension,
    ComparisonResponse,
    DocumentMetadata,
)
from app.retrieval.hybrid_retriever import retrieve_relevant_chunks
from app.retrieval.vector_store import FaissDocumentStore

COMPARISON_DIMENSIONS = [
    ("Research objectives", "research objective aim goal problem statement"),
    ("Methodologies", "methodology approach pipeline framework"),
    ("Algorithms", "algorithm model architecture baseline"),
    ("Datasets", "dataset corpus benchmark training samples"),
    ("Evaluation metrics", "evaluation metric accuracy precision recall f1 mrr latency"),
    ("Results", "results performance score comparison improvement"),
    ("Limitations", "limitations drawbacks constraints"),
    ("Research gaps", "future work open question research gap"),
]


def compare_papers(
    store: FaissDocumentStore,
    papers: List[DocumentMetadata],
) -> ComparisonResponse:
    """Compare two or more papers across structured dimensions with supporting citations."""
    dimensions: List[ComparisonDimension] = []
    llm_used = False

    for dim_name, query_terms in COMPARISON_DIMENSIONS:
        paper_entries: Dict[str, str] = {}
        dim_citations: List[Citation] = []

        for paper in papers:
            hits = retrieve_relevant_chunks(
                store=store,
                query=f"{dim_name} {query_terms}",
                embedding_model=settings.EMBEDDING_MODEL,
                doc_ids=[paper.doc_id],
                top_k=2,
                mode="hybrid",
            )
            dim_citations.extend(_to_citations(hits))

            if not hits:
                paper_entries[paper.doc_id] = "Not explicitly found in extracted text."
                continue

            if is_llm_configured():
                context = _build_context_block(hits)
                prompt = (
                    f"Excerpts from '{paper.filename}':\n{context}\n\n"
                    f"Summarize '{dim_name}' for this paper in 1-3 sentences with [Page X] citations. "
                    "If not present, reply 'Not explicitly stated in retrieved excerpts.'"
                )
                try:
                    paper_entries[paper.doc_id] = generate_text(RAG_SYSTEM_PROMPT, prompt)
                    llm_used = True
                    continue
                except Exception:
                    pass

            excerpt = " ".join(f"[Page {h.chunk.page_number}] {h.chunk.text[:200].strip()}..." for h in hits)
            paper_entries[paper.doc_id] = excerpt

        dimensions.append(
            ComparisonDimension(
                dimension=dim_name,
                paper_entries=paper_entries,
                citations=dim_citations,
            )
        )

    return ComparisonResponse(
        papers=papers,
        dimensions=dimensions,
        llm_used=llm_used,
    )
