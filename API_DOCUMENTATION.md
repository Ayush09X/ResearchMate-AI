# API Documentation — ResearchMate AI

Base URL (local development): `http://127.0.0.1:8000/api`  
Interactive OpenAPI / Swagger UI: `http://127.0.0.1:8000/docs`

## System & Settings

### `GET /api/health`
Returns service status, active embedding model, LLM provider configuration state, and indexed document count.

### `GET /api/settings` & `PUT /api/settings`
Read or update runtime embedding model, chunk size, overlap, top-k, and optional LLM provider settings. Updates last until restart. The settings response omits API key fields. See [access and privacy](docs/security.md).

## Documents

### `POST /api/documents/upload`
- **Content-Type:** `multipart/form-data` (`file`: `.pdf`)
- **Validation:** Rejects non-`.pdf` (`415`), empty/corrupted PDFs (`400`), oversized files (`413`), and scanned/image-only PDFs without extractable text (`422`).
- **Response (`201`):** `DocumentMetadata` JSON (`doc_id`, `filename`, `title`, `page_count`, `chunk_count`, `processing_time_ms`, `pages_preview`).

### `GET /api/documents`
Lists all uploaded documents sorted newest first.

### `GET /api/documents/{doc_id}`
Returns full metadata and page-by-page extracted text for a document (`404` if not found).

### `GET /api/documents/{doc_id}/file`
Streams the original uploaded PDF (`application/pdf`).

### `DELETE /api/documents/{doc_id}`
Deletes the PDF, metadata JSON, FAISS index, and chunk metadata.

## RAG, Chat & Intelligence

### `POST /api/rag/query`
- **Body:**
  ```json
  {
    "question": "Which dataset was used?",
    "doc_ids": ["a1b2c3d4e5f6"],
    "top_k": 5,
    "retrieval_mode": "hybrid"
  }
  ```
- Omit `top_k` to use `DEFAULT_TOP_K`. Set `include_debug` to `true` for a retrieval trace. `citations_validated` reports evidence ID checks, not semantic verification.
- **Modes:** `dense`, `bm25`, `hybrid`, `hybrid_rerank`.
- **Response:** `answer`, `grounded`, `insufficient_evidence`, `llm_used`, `retrieval_latency_ms`, `citations[]` (with `page_number`, `score`, `snippet`).

### `POST /api/chat`
Send `message` and optional `doc_ids`, `top_k` and `retrieval_mode`. Pass `conversation_id: null` to start a new conversation or reuse an existing `conversation_id`.

### `GET /api/chat/conversations` & `GET /api/chat/conversations/{conversation_id}`
Lists recent conversations or retrieves message history.

### `POST /api/documents/{doc_id}/summary`
Generates a 9-section structured research summary with supporting page numbers.

### `POST /api/documents/{doc_id}/insights`
Extracts findings, algorithms, datasets, evaluation metrics, limitations, and research gaps.

### `POST /api/terminology/explain`
- **Body:** `{"term": "Reciprocal Rank Fusion", "doc_id": "..."}`
- Returns simple explanation, technical explanation, example, paper context, and citations.

### `POST /api/compare`
- **Body:** `{"doc_ids": ["id1", "id2"]}` (2 to 4 documents)
- Returns 8 comparison dimensions with per-paper entries and citations.

## Evaluation

### `GET /api/experiments/results`
Returns benchmark dataset metadata and all measured experiment JSON files from `evaluation/results/`.
