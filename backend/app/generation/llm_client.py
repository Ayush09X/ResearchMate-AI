"""Configurable LLM provider client (OpenAI-compatible, Gemini, Hugging Face, or none)."""

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse
import httpx

from app.core.config import settings

_SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z\-_]{20,}"),
    re.compile(r"sk-[0-9A-Za-z\-_]{16,}"),
    re.compile(r"hf_[0-9A-Za-z]{16,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/=]+", re.IGNORECASE),
    re.compile(r"([?&]key=)[^&\s]+", re.IGNORECASE),
]


class LLMProviderError(RuntimeError):
    """Sanitized provider exception that never exposes credentials or raw HTTP URLs."""


@dataclass
class GenerationResult:
    text: str
    finish_reason: str = "stop"
    truncated: bool = False


def sanitize_error_message(raw_message: str) -> str:
    """Redact API keys, tokens, and query-string secrets from error strings."""
    cleaned = str(raw_message)
    for pat in _SECRET_PATTERNS:
        cleaned = pat.sub("[REDACTED]", cleaned)
    for secret in (
        settings.GEMINI_API_KEY.strip(),
        settings.OPENAI_API_KEY.strip(),
        settings.HF_API_TOKEN.strip(),
        settings.API_ACCESS_TOKEN.strip(),
    ):
        if secret and len(secret) >= 6:
            cleaned = cleaned.replace(secret, "[REDACTED]")
    return cleaned


def is_llm_configured() -> bool:
    """Return True when an external/local LLM provider has the required configuration."""
    provider = settings.LLM_PROVIDER.lower().strip()
    if provider == "openai_compatible":
        hostname = (urlparse(settings.OPENAI_BASE_URL).hostname or "").lower()
        is_local = hostname in {"localhost", "127.0.0.1", "::1"}
        return bool(settings.OPENAI_API_KEY.strip() or is_local)
    if provider == "gemini":
        return bool(settings.GEMINI_API_KEY.strip())
    if provider == "huggingface":
        return bool(settings.HF_API_TOKEN.strip())
    return False


def _raise_sanitized_http_error(provider: str, exc: Exception) -> None:
    if isinstance(exc, httpx.HTTPStatusError):
        status_code = exc.response.status_code
        raise LLMProviderError(f"{provider} request failed with HTTP {status_code}.") from None
    if isinstance(exc, httpx.RequestError):
        raise LLMProviderError(f"{provider} network/timeout error.") from None
    raise LLMProviderError(f"{provider} invalid response [REDACTED].") from None


def generate_text_with_meta(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.1,
    max_tokens: int = 1500,
    json_mode: bool = False,
) -> GenerationResult:
    """Call the configured LLM provider and return text plus finish-reason metadata."""
    provider = settings.LLM_PROVIDER.lower().strip()
    if not is_llm_configured():
        raise LLMProviderError("No LLM provider is configured.")

    if provider == "openai_compatible":
        url = f"{settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if settings.OPENAI_API_KEY.strip():
            headers["Authorization"] = f"Bearer {settings.OPENAI_API_KEY.strip()}"
        payload = {
            "model": settings.OPENAI_MODEL,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
            choice = data["choices"][0]
            finish = str(choice.get("finish_reason") or "unknown")
            return GenerationResult(
                text=choice["message"]["content"].strip(),
                finish_reason=finish,
                truncated=finish.lower() in {"length", "max_tokens"},
            )
        except Exception as exc:
            _raise_sanitized_http_error("OpenAI-compatible", exc)

    if provider == "gemini":
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent"
        )
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": settings.GEMINI_API_KEY.strip(),
        }
        gen_cfg: dict = {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        }
        if json_mode:
            gen_cfg["responseMimeType"] = "application/json"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": gen_cfg,
        }
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
            cand = data["candidates"][0]
            finish = str(cand.get("finishReason") or "unknown")
            text = "".join(
                part.get("text", "") for part in cand.get("content", {}).get("parts", [])
                if not part.get("thought")
            ).strip()
            return GenerationResult(
                text=text,
                finish_reason=finish,
                truncated=finish.upper() in {"MAX_TOKENS", "LENGTH"},
            )
        except Exception as exc:
            _raise_sanitized_http_error("Gemini", exc)

    if provider == "huggingface":
        url = f"https://api-inference.huggingface.co/models/{settings.HF_MODEL}/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.HF_API_TOKEN.strip()}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.HF_MODEL,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=60.0) as client:
                resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
            choice = data["choices"][0]
            finish = str(choice.get("finish_reason") or "unknown")
            return GenerationResult(
                text=choice["message"]["content"].strip(),
                finish_reason=finish,
                truncated=finish.lower() in {"length", "max_tokens"},
            )
        except Exception as exc:
            _raise_sanitized_http_error("Hugging Face", exc)

    raise LLMProviderError(f"Unsupported LLM provider: {provider}")


def generate_text(system_prompt: str, user_prompt: str, temperature: float = 0.1) -> str:
    """Backward-compatible text wrapper which refuses empty/truncated output."""
    result = generate_text_with_meta(system_prompt, user_prompt, temperature=temperature)
    if not result.text.strip():
        raise LLMProviderError("LLM returned an empty response.")
    if result.truncated:
        raise LLMProviderError("LLM response was truncated; no incomplete answer was returned.")
    if result.finish_reason.lower() not in {"stop", "eos_token", "end_turn"}:
        raise LLMProviderError("Generation blocked or incomplete.")
    return result.text
