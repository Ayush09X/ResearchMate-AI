import json
from types import SimpleNamespace
import pytest
from app.generation import rag_pipeline as r
from app.generation.llm_client import GenerationResult

hits = {"c": SimpleNamespace(chunk=SimpleNamespace(page_number=9))}
valid = json.dumps({"key":[{"text":"Supported.","ids":["c"]}]})


def test_fences():
    assert r._parse("```json\n"+valid+"\n```", ["key"], hits)["key"]["Supported."] == ["c"]


@pytest.mark.parametrize("raw", ["", "{", "{}", '{"key":1}', valid.replace('"c"', '"bad"'), valid.replace("Supported.", "partial")])
def test_invalid(raw):
    with pytest.raises(ValueError):
        r._parse(raw, ["key"], hits)


@pytest.mark.parametrize("status", ["truncated", "invalid", "failure"])
def test_recovery(monkeypatch, status):
    monkeypatch.setattr(r, "is_llm_configured", lambda: True)
    monkeypatch.setattr(r, "_build_context_block", lambda _: "context")
    calls = []
    def provider(*args, **kwargs):
        calls.append(kwargs["max_tokens"])
        if status == "failure":
            raise r.LLMProviderError("fake-secret")
        return GenerationResult("{" if status == "invalid" else valid, truncated=status=="truncated")
    monkeypatch.setattr(r, "generate_text_with_meta", provider)
    data, error = r._generate("test", ["key"], hits, "")
    assert not data and status in error and "fake-secret" not in error
    assert len(calls) == (1 if status == "failure" else 2)


def test_terms():
    from app.models.schemas import ChunkRecord
    c = ChunkRecord(chunk_id="c", doc_id="d", filename="f", page_number=1, chunk_index=0,
                    token_count=10, text="Unrelated. COX‑2 is measured.")
    store = SimpleNamespace(load_all_chunks=lambda **kw:[c])
    assert r._term_hits(store, "COX-2", "d")["c"].chunk.text.startswith("COX")
    assert not r._term_hits(store, "Transformer architecture", "d")


@pytest.mark.parametrize("marker,valid", [
    ("[abc_p9_c19]", True),
    ("[Evidence abc_p9_c19]", True),
    ("[abc_p9_c19] [abc_p9_c99]", False),
    ("[other_p9_c19]", False),
    ("[Page 9]", False),
    ("[abc_p9_c19, abc_p9_c19]", True),
    ("[Evidence abc_p9_c19, other_p9_c19]", False),
    ("[abc_p9_c19, bogus]", False),
])
def test_ask_paper_citation_formats(monkeypatch, marker, valid):
    from app.models.schemas import ChunkRecord
    chunk = ChunkRecord(chunk_id="abc_p9_c19", doc_id="abc", filename="study.pdf",
                        page_number=9, chunk_index=19, token_count=4, text="Value 42.")
    hit = r.ScoredChunk(chunk=chunk, score=1, method="hybrid")
    monkeypatch.setattr(r, "retrieve_relevant_chunks", lambda **kw: [hit])
    monkeypatch.setattr(r, "is_llm_configured", lambda: True)
    monkeypatch.setattr(r, "generate_text", lambda *args: "**42** " + marker)
    result = r.answer_question(None, "What value?")
    assert result.citations_validated is result.grounded is valid
    assert [c.chunk_id for c in result.citations] == (["abc_p9_c19"] if valid else [])
    if valid:
        assert result.answer == "**42** [study.pdf · Page 9]"

def test_document_aliases():
    from app.models.schemas import ChunkRecord
    chunks = [ChunkRecord(chunk_id=str(i), doc_id="d", filename="f", page_number=1,
                          chunk_index=i, token_count=10, text=text)
              for i, text in enumerate(["Synthetic Test (ST) is measured.", "ST is recorded."])]
    store = SimpleNamespace(load_all_chunks=lambda **kwargs: chunks)
    assert set(r._term_hits(store, "Synthetic Test", "d")) == set(r._term_hits(store, "ST", "d")) == {"0", "1"}
    assert not r._term_hits(store, "Synthetic Trial", "d")


def test_followup_query(monkeypatch):
    captured = {}
    monkeypatch.setattr(r, "retrieve_relevant_chunks", lambda **kw: captured.update(kw) or [])
    history = [r.ChatMessage(role="user", content="Describe compound A.")]
    result = r.answer_question(None, "What was its affinity?", history=history)
    assert "compound A" in captured["query"]
    assert not result.grounded and not result.citations


