# Architecture

Vite proxies development requests under `/api` to FastAPI. [Routes](backend/app/api/routes.py) delegate PDF processing and conversation storage to the [document and chat services](backend/app/services/). Retrieval runs locally. Generation uses the configured provider.

## Components

| Layer | Module | Responsibility |
|---|---|---|
| **Core** | `backend/app/core/config.py` | Environment-driven configuration via Pydantic Settings. |
| **Security** | `backend/app/core/security.py` | PDF header/size validation, filename sanitization, path traversal guard, prompt-injection sanitization, optional Bearer auth. |
| **Ingestion** | `backend/app/ingestion/pdf_processor.py` | Page-by-page PyMuPDF extraction and scanned/empty PDF rejection. |
| **Chunking** | `backend/app/ingestion/chunker.py` | Sentence-aware overlapping chunks preserving exact `page_number`. |
| **Embeddings** | `backend/app/embeddings/embedder.py` | Lazy-cached CPU `SentenceTransformer` encoding with L2 normalization. |
| **Vector Store** | `backend/app/retrieval/vector_store.py` | Per-document `faiss.IndexFlatIP` + JSON chunk metadata storage. |
| **BM25 & Hybrid** | `backend/app/retrieval/bm25_retriever.py`, `hybrid_retriever.py` | `BM25Okapi` keyword scoring, Reciprocal Rank Fusion (`k=60`), and optional `CrossEncoder` reranking. |
| **RAG & Intelligence** | `backend/app/generation/rag_pipeline.py`, `llm_client.py` | Question answering, citation validation, 9-part summary, insights, terminology explainer. |
| **Comparison** | `backend/app/comparison/paper_comparator.py` | Side-by-side 8-dimension comparison across 2–4 papers with citations. |
| **Evaluation** | `backend/app/evaluation/metrics.py`, `evaluation/experiments/run_experiments.py` | Precision@K, Recall@K, MRR, text overlap, and latency/RAM benchmarks. |

## Storage

Relative `DATA_DIR` paths resolve from `backend/`. The default is `backend/data/`.

- `uploads/<doc_id>.pdf` — Validated original PDF file.
- `metadata/<doc_id>.json` — `DocumentMetadata` including page previews and processing time.
- `indexes/<doc_id>.faiss` — Per-document FAISS `IndexFlatIP` vector index.
- `indexes/<doc_id>_chunks.json` — Chunk text and page metadata aligned 1:1 with FAISS vector IDs.
- `conversations/<conv_id>.json` — Multi-turn chat history and citations.

Deleting a document does not remove references to it from saved conversations.
