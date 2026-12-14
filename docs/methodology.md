# Retrieval and evaluation methodology

## Ingestion

PyMuPDF extracts text page by page. The backend rejects PDFs with fewer than 30 extracted characters per page on average. This heuristic can reject short documents. No OCR is performed.

Chunks stay within page boundaries. The default window and overlap are approximately 512 and 64 tokens. The chunker estimates length from words and prefers sentence boundaries. Model tokenizers can truncate longer inputs.

## Retrieval

FAISS uses inner products of normalized Sentence Transformer vectors for cosine similarity. BM25 ranks lexical matches. Hybrid search sums reciprocal rank contributions of `1 / (60 + rank)` from both rankings. Each search considers up to `max(2 × top_k, 10)` candidates before fusion.

In reranking mode a cross-encoder scores the fused candidates. If reranking fails, the fallback combines lexical overlap and fusion scores. The API reports the retrieval method on each citation.

## Evidence and evaluation

Ask Paper and Chat check generated evidence IDs against retrieved chunks and derive pages from stored metadata. Structured generation checks claim references against the selected evidence. These checks cannot establish that a passage supports every claim. With generation disabled, Ask Paper can show retrieved excerpts.

The [evaluation runner](../evaluation/experiments/run_experiments.py) compares a retrieved chunk's document and page with the reference pair for each answerable question.

- Precision@K is the fraction of returned items up to K that match. Multiple chunks on one page can count separately.
- Recall@K counts each relevant page once. Each benchmark question has one reference page.
- MRR averages the reciprocal rank of the first match, using zero for a miss.
- Context overlap measures token overlap between the expected answer and retrieved passages. It cannot verify factual correctness.

[Recorded results](../EXPERIMENTS.md) include latency and process memory.
