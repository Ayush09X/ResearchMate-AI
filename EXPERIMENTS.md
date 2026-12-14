# Historical benchmark results

These measurements come from a CPU-only Windows 11 machine with 8 GB of RAM. The [recorded JSON](evaluation/results/) covers synthetic PDFs. Results describe the implementation at the time of measurement. They do not predict accuracy on published papers, complex layouts or current live model responses.

See [methodology](docs/methodology.md) for metric definitions.

## Experiment 1: Embedding Model Comparison

- Dataset: `evaluation/datasets/eval_dataset.json` (3 papers, 13 answerable queries)
- Config: `chunk_size=512`, `chunk_overlap=64`, `retrieval_mode=dense`, `top_k=3`

| Model | Status | Avg PDF Extract (ms) | Total Index (ms) | Precision@3 | Recall@3 | MRR | Avg Query Latency (ms) |
|---|---|---:|---:|---:|---:|---:|---:|
| `all-MiniLM-L6-v2` | Completed | 16.12 | 2085.24 | 0.2820 | 0.8462 | 0.6026 | 25.56 |
| `BAAI/bge-small-en-v1.5` | Completed | 9.84 | 2715.91 | 0.2820 | 0.8462 | 0.7179 | 34.74 |

## Experiment 2: Chunk-Size Comparison (Long 6-Page Synthetic Benchmark)

- Dataset: `evaluation/datasets/long_chunk_eval_dataset.json` (`sample_data/paper_long_eval_2024.pdf`, 6 dense pages, 8 queries)
- Config: `embedding_model=all-MiniLM-L6-v2`, `retrieval_mode=hybrid`, `top_k=3`

| Chunk Size (tokens) | Overlap | Total Chunks | Precision@3 | Recall@3 | MRR | Avg Query Latency (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 256 | 32 | 14 | 0.4167 | 0.8750 | 0.7917 | 20.41 |
| 512 | 64 | 7 | 0.3750 | 1.0000 | 0.7917 | 22.16 |
| 1024 | 128 | 6 | 0.3333 | 1.0000 | 0.8542 | 19.61 |

## Experiment 3: Retrieval Strategy Comparison

- Dataset: `evaluation/datasets/eval_dataset.json` (13 answerable queries)
- Config: `embedding_model=all-MiniLM-L6-v2`, `chunk_size=512`, `top_k=3`

| Retrieval Mode | Precision@3 | Recall@3 | MRR | Avg Query Latency (ms) |
|---|---:|---:|---:|---:|
| `dense` (FAISS) | 0.2820 | 0.8462 | 0.6026 | 20.35 |
| `bm25` (BM25Okapi) | 0.2820 | 0.8462 | 0.8077 | 4.25 |
| `hybrid` (RRF `k=60`) | 0.2820 | 0.8462 | 0.6923 | 21.91 |
| `hybrid_rerank` (CrossEncoder) | 0.3333 | 1.0000 | 0.7820 | 615.87 |

## Experiment 4: Grounding, Citation & Optional LLM Evaluation

- Config: `llm_configured=false`, `retrieval_mode=hybrid`, `top_k=3`
- Citation Hit Rate: `0.8462` (11/13 answerable queries retrieved the exact ground-truth page in top 3)
- Context Support Overlap: `0.6201`
- Unanswerable Detection Rate: `1.0000` (2/2 out-of-domain queries flagged below dense threshold)
- LLM Generation Status: `pending_llm_api_key`

The two unanswerable questions were scored using a dense similarity cutoff of 0.35. This measures a retrieval heuristic, not the refusal behavior of a language model.

## Experiment 5: System Performance & Memory

- Average PDF Extraction Time: `16.12 ms` per paper
- Corpus Indexing Time (3 papers, 12 chunks): `2085.24 ms`
- Hybrid Retrieval Latency: `21.91 ms` per query
- Process Resident Memory (RSS): `847.0 MB`
- LLM Response Time: `pending_llm_api_key`

## Reproduction

Run the following from the repository root in a separate working copy. The script writes to `evaluation/results/` and can overwrite existing measurements.

```powershell
backend\.venv\Scripts\python.exe evaluation\experiments\run_experiments.py
```

With a provider configured, append `--eval-llm` to include generation. This can send sample excerpts to the provider and incur charges. The recorded run did not measure live generation.
