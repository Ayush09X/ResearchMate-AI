"""PDF text extraction, metadata parsing, and scanned-PDF detection using PyMuPDF."""

import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List
import fitz  # PyMuPDF
from fastapi import HTTPException, status

from app.models.schemas import PageContent

MIN_AVG_CHARS_PER_PAGE = 30


@dataclass
class ExtractedPDF:
    title: str
    page_count: int
    total_chars: int
    pages: List[PageContent]
    processing_time_ms: float
    is_scanned: bool


def _clean_page_text(raw_text: str) -> str:
    """Normalize line breaks and whitespace while keeping paragraph structure."""
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf_text(pdf_path: Path, fallback_title: str) -> ExtractedPDF:
    """Extract page-level text from a PDF file and reject scanned or empty documents."""
    start = time.perf_counter()
    try:
        doc = fitz.open(pdf_path)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Corrupted or unreadable PDF file: {exc}",
        ) from exc

    try:
        if doc.is_encrypted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Encrypted or password-protected PDFs are not supported.",
            )

        page_count = len(doc)
        if page_count == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded PDF contains zero pages.",
            )

        pages: List[PageContent] = []
        total_chars = 0

        for idx in range(page_count):
            page = doc[idx]
            cleaned = _clean_page_text(page.get_text("text"))
            char_count = len(cleaned)
            total_chars += char_count
            pages.append(
                PageContent(
                    page_number=idx + 1,
                    text=cleaned,
                    char_count=char_count,
                )
            )

        avg_chars = total_chars / max(page_count, 1)
        is_scanned = total_chars == 0 or avg_chars < MIN_AVG_CHARS_PER_PAGE
        if is_scanned:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    "No extractable text found. This PDF appears to be scanned or image-only. "
                    "OCR is not enabled in this MVP."
                ),
            )

        meta_title = (doc.metadata or {}).get("title", "").strip()
        if not meta_title and pages and pages[0].text:
            first_line = pages[0].text.splitlines()[0].strip()
            meta_title = first_line[:140] if len(first_line) > 4 else fallback_title
        title = meta_title or fallback_title

        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        return ExtractedPDF(
            title=title,
            page_count=page_count,
            total_chars=total_chars,
            pages=pages,
            processing_time_ms=elapsed_ms,
            is_scanned=False,
        )
    finally:
        doc.close()
