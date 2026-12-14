"""Mocked regressions for provider safety and generation reliability."""

import pytest

from app.core.config import settings
from app.generation import llm_client


class _Response:
    def raise_for_status(self):
        return None

    def json(self):
        return {
            "candidates": [
                {"finishReason": "STOP", "content": {"parts": [{"text": "{}"}]}}
            ]
        }


class _Client:
    calls = []

    def __init__(self, **_kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return _Response()


def test_gemini_uses_header_not_query_key(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIza_fake_test_key_123456789012345")
    _Client.calls.clear()
    monkeypatch.setattr(llm_client.httpx, "Client", _Client)

    result = llm_client.generate_text_with_meta("system", "question")

    assert result.text == "{}"
    url, kwargs = _Client.calls[0]
    assert "key=" not in url
    assert kwargs["headers"]["x-goog-api-key"] == settings.GEMINI_API_KEY


def test_provider_exception_is_sanitized(monkeypatch):
    fake_key = "AIza_fake_test_key_123456789012345"
    monkeypatch.setattr(settings, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", fake_key)

    class BrokenClient(_Client):
        def post(self, _url, **_kwargs):
            raise RuntimeError(f"provider rejected {fake_key}?key={fake_key}")

    monkeypatch.setattr(llm_client.httpx, "Client", BrokenClient)
    with pytest.raises(llm_client.LLMProviderError) as error:
        llm_client.generate_text_with_meta("system", "question")
    assert fake_key not in str(error.value)
    assert "[REDACTED]" in str(error.value)


def test_text_wrapper_rejects_empty_and_truncated(monkeypatch):
    monkeypatch.setattr(
        llm_client,
        "generate_text_with_meta",
        lambda *_args, **_kwargs: llm_client.GenerationResult(text="", finish_reason="STOP"),
    )
    with pytest.raises(llm_client.LLMProviderError, match="empty"):
        llm_client.generate_text("system", "question")

    monkeypatch.setattr(
        llm_client,
        "generate_text_with_meta",
        lambda *_args, **_kwargs: llm_client.GenerationResult(text="partial", truncated=True),
    )
    with pytest.raises(llm_client.LLMProviderError, match="truncated"):
        llm_client.generate_text("system", "question")
