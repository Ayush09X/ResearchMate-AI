"""End-to-end FastAPI integration tests using TestClient."""

import fitz
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app


def _make_pdf_bytes(pages_text):
    doc = fitz.open()
    for text in pages_text:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(50, 50, 545, 780), text, fontsize=11)
    data = doc.tobytes()
    doc.close()
    return data


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(settings, "LLM_PROVIDER", "none")
    from app.api import routes
    from app.retrieval.vector_store import FaissDocumentStore
    from app.services.chat_service import ChatService
    from app.services.document_service import DocumentService

    store = FaissDocumentStore(indexes_dir=tmp_path / "indexes")
    routes.doc_service = DocumentService(store=store)
    routes.chat_service = ChatService(store=store)
    return TestClient(app)


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is False


def test_full_rag_workflow(client):
    pdf1 = _make_pdf_bytes([
        "Paper A: Adaptive Hybrid Retrieval uses FAISS and BM25 on the SciFact dataset.",
        "Results show Precision@5 = 0.84 and MRR = 0.89. Limitation: no OCR for scanned PDFs.",
    ])
    pdf2 = _make_pdf_bytes([
        "Paper B: Quantized DistilBERT with LoRA achieves 91.4% F1 on AG News.",
        "CPU latency is 18.2 ms. Limitation: sequences over 1024 tokens are truncated.",
    ])

    # Reject unsupported format
    bad = client.post(
        "/api/documents/upload",
        files={"file": ("bad.txt", b"hello", "text/plain")},
    )
    assert bad.status_code == 415

    # Upload 2 valid PDFs
    r1 = client.post(
        "/api/documents/upload",
        files={"file": ("paper_a.pdf", pdf1, "application/pdf")},
    )
    assert r1.status_code == 201
    doc1 = r1.json()

    r2 = client.post(
        "/api/documents/upload",
        files={"file": ("paper_b.pdf", pdf2, "application/pdf")},
    )
    assert r2.status_code == 201
    doc2 = r2.json()

    # List documents
    listed = client.get("/api/documents")
    assert listed.status_code == 200
    assert listed.json()["total"] == 2

    # Grounded RAG query
    q_res = client.post(
        "/api/rag/query",
        json={"question": "Which dataset does Paper A use?", "doc_ids": [doc1["doc_id"]], "retrieval_mode": "hybrid"},
    )
    assert q_res.status_code == 200
    q_body = q_res.json()
    assert len(q_body["citations"]) >= 1
    assert q_body["citations"][0]["page_number"] == 1

    # Unanswerable query under dense mode
    u_res = client.post(
        "/api/rag/query",
        json={"question": "What is the price of crude oil in 1990?", "retrieval_mode": "dense"},
    )
    assert u_res.status_code == 200
    assert u_res.json()["insufficient_evidence"] is True

    # Summary, Insights, Terminology, Chat, Compare
    assert client.post(f"/api/documents/{doc1['doc_id']}/summary").status_code == 200
    assert client.post(f"/api/documents/{doc1['doc_id']}/insights").status_code == 200
    assert client.post("/api/terminology/explain", json={"term": "FAISS", "doc_id": doc1["doc_id"]}).status_code == 200
    assert client.post("/api/chat", json={"message": "What are the limitations?"}).status_code == 200
    assert client.post("/api/compare", json={"doc_ids": [doc1["doc_id"], doc2["doc_id"]]}).status_code == 200

    # Delete document
    del_res = client.delete(f"/api/documents/{doc1['doc_id']}")
    assert del_res.status_code == 200
    assert client.get("/api/documents").json()["total"] == 1
