# ResearchMate AI

ResearchMate AI helps you search academic PDFs and inspect the pages behind an answer. A React reader connects to a FastAPI service that extracts text with PyMuPDF and searches it with FAISS and BM25.

You can upload and search documents locally without an API key. An optional language model adds answers, research chat, structured summaries, research insights, terminology explanations and paper comparisons.

## Run locally

Use Python 3.11 and a recent Node.js LTS release with npm. Start both PowerShell sessions from the repository root.

### Backend

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Open [the reader](http://localhost:5173/reader) and upload a [sample PDF](sample_data/). The first use of an embedding model or reranker may require a download. [FastAPI's interactive documentation](http://127.0.0.1:8000/docs) lists the request and response schemas.

## Configuration and privacy

The default provider is `none`. For generation, set `LLM_PROVIDER` in your environment or a local `backend/.env` file. Use `gemini` with `GEMINI_API_KEY`, `huggingface` with `HF_API_TOKEN`, or `openai_compatible` with `OPENAI_BASE_URL`, `OPENAI_MODEL` and a key if required (`OPENAI_API_KEY`). Environment variables take precedence. Changes made in Settings last for the server process.

Remote providers receive prompts, document excerpts and potentially chat history. Use only documents you have permission to share. The application is intended for local, single-user use. Read the [security notes](docs/security.md) before exposing it to a network.

## Limitations

- There is no OCR. The extractor can reject sparse documents and flatten tables or multi-column text.
- Chunk lengths are estimates. Long passages can exceed a model's input limit. Keep the query embedding model consistent with the indexed documents.
- A valid citation identifies a retrieved passage. Check the source for factual accuracy, units and attribution.

## Tests

Run these commands from the repository root after installing both sets of dependencies.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest -q
Set-Location ..\frontend
node --test answer.test.mjs
npm.cmd run build
```

## Technical documentation

[Architecture](ARCHITECTURE.md) · [API reference](API_DOCUMENTATION.md) · [Retrieval and evaluation methodology](docs/methodology.md) · [Historical synthetic benchmarks](EXPERIMENTS.md)

## License

[MIT License](LICENSE).
