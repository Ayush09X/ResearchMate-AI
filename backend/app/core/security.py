"""Security helpers: file validation, path safety, prompt-injection mitigation, and optional auth."""

import re
import secrets
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse
from fastapi import Header, HTTPException, status

from app.core.config import settings

PDF_MAGIC_BYTES = b"%PDF-"
DOC_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")

# Patterns commonly seen in indirect prompt injection inside untrusted documents
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"system\s*:\s*you\s+are\s+now", re.IGNORECASE),
    re.compile(r"<\s*/?\s*(system|assistant|instruction)\s*>", re.IGNORECASE),
]


def sanitize_filename(filename: str) -> str:
    """Strip directory components and unsafe characters from an uploaded filename."""
    base = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned or "document.pdf"


def safe_join(base_dir: Path, target_name: str) -> Path:
    """Resolve a path inside base_dir and reject directory traversal attempts."""
    resolved_base = base_dir.resolve()
    candidate = (resolved_base / target_name).resolve()
    if resolved_base not in candidate.parents and candidate != resolved_base:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file or resource path.",
        )
    return candidate


def validate_pdf_upload(filename: str, content: bytes, max_size_mb: int) -> None:
    """Validate extension, non-empty payload, size limit, and PDF magic header."""
    if not filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file format. Only .pdf files are accepted.",
        )

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    max_bytes = max_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {max_size_mb} MB size limit.",
        )

    if not content[:1024].lstrip().startswith(PDF_MAGIC_BYTES):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file: missing %PDF- header.",
        )


def sanitize_untrusted_text(text: str) -> str:
    """Neutralize obvious prompt-injection markers in untrusted PDF text."""
    sanitized = text
    for pattern in INJECTION_PATTERNS:
        sanitized = pattern.sub("[redacted-instruction-like-text]", sanitized)
    return sanitized


def validate_doc_id(doc_id: str) -> str:
    """Ensure document IDs contain only safe alphanumeric, underscore, or hyphen characters."""
    if not doc_id or not DOC_ID_PATTERN.match(doc_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document identifier format.",
        )
    return doc_id


def validate_http_url(url: str) -> str:
    """Ensure configurable external provider URLs use http or https schemes."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL: must use http:// or https:// with a valid host.",
        )
    return url.strip()


def verify_optional_access_token(authorization: Optional[str] = Header(default=None)) -> None:
    """Enforce Bearer token authentication only when API_ACCESS_TOKEN is configured."""
    expected = settings.API_ACCESS_TOKEN.strip()
    if not expected:
        return
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization Bearer token.",
        )
    token = authorization.removeprefix("Bearer ").strip()
    if not secrets.compare_digest(token, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid access token.",
        )
