"""Document ingestion, metadata persistence, and lifecycle management."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from fastapi import HTTPException, status

from app.core.config import settings
from app.core.security import safe_join, sanitize_filename, validate_pdf_upload
from app.ingestion.chunker import chunk_pages
from app.ingestion.pdf_processor import extract_pdf_text
from app.models.schemas import DocumentMetadata
from app.retrieval.vector_store import FaissDocumentStore


class DocumentService:
    """Coordinates PDF validation, extraction, chunking, indexing, and metadata storage."""

    def __init__(self, store: Optional[FaissDocumentStore] = None) -> None:
        self.store = store or FaissDocumentStore()

    def _meta_path(self, doc_id: str) -> Path:
        return safe_join(settings.metadata_dir, f"{doc_id}.json")

    def _pdf_path(self, doc_id: str) -> Path:
        return safe_join(settings.uploads_dir, f"{doc_id}.pdf")

    def ingest_pdf(self, filename: str, content: bytes) -> DocumentMetadata:
        """Validate, save, extract, chunk, and index an uploaded PDF."""
        safe_name = sanitize_filename(filename)
        validate_pdf_upload(safe_name, content, settings.MAX_FILE_SIZE_MB)

        doc_id = uuid.uuid4().hex[:12]
        pdf_path = self._pdf_path(doc_id)
        pdf_path.write_bytes(content)

        try:
            extracted = extract_pdf_text(pdf_path, fallback_title=safe_name)
            chunks = chunk_pages(
                doc_id=doc_id,
                filename=safe_name,
                pages=extracted.pages,
                chunk_size_tokens=settings.CHUNK_SIZE_TOKENS,
                chunk_overlap_tokens=settings.CHUNK_OVERLAP_TOKENS,
            )
            self.store.add_document_chunks(
                doc_id=doc_id,
                chunks=chunks,
                model_name=settings.EMBEDDING_MODEL,
            )
        except Exception:
            # Clean up temporary PDF and partial index if ingestion fails
            if pdf_path.exists():
                pdf_path.unlink()
            self.store.delete_document(doc_id)
            raise

        metadata = DocumentMetadata(
            doc_id=doc_id,
            filename=safe_name,
            title=extracted.title,
            page_count=extracted.page_count,
            total_chars=extracted.total_chars,
            chunk_count=len(chunks),
            embedding_model=settings.EMBEDDING_MODEL,
            chunk_size_tokens=settings.CHUNK_SIZE_TOKENS,
            processing_time_ms=extracted.processing_time_ms,
            uploaded_at=datetime.utcnow(),
            is_scanned=False,
            pages_preview=extracted.pages,
        )
        self._meta_path(doc_id).write_text(
            metadata.model_dump_json(indent=2),
            encoding="utf-8",
        )
        return metadata

    def list_documents(self) -> List[DocumentMetadata]:
        """Return all uploaded documents sorted newest first."""
        docs: List[DocumentMetadata] = []
        for path in settings.metadata_dir.glob("*.json"):
            try:
                docs.append(DocumentMetadata.model_validate_json(path.read_text(encoding="utf-8")))
            except Exception:
                continue
        docs.sort(key=lambda d: d.uploaded_at, reverse=True)
        return docs

    def get_document(self, doc_id: str) -> DocumentMetadata:
        """Load metadata for a single document or raise 404."""
        meta_path = self._meta_path(doc_id)
        if not meta_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document '{doc_id}' not found.",
            )
        return DocumentMetadata.model_validate_json(meta_path.read_text(encoding="utf-8"))

    def get_pdf_file_path(self, doc_id: str) -> Path:
        """Return the validated PDF path for viewing/downloading."""
        self.get_document(doc_id)
        pdf_path = self._pdf_path(doc_id)
        if not pdf_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="PDF binary file is missing on disk.",
            )
        return pdf_path

    def delete_document(self, doc_id: str) -> bool:
        """Delete PDF file, metadata JSON, FAISS index, and chunk JSON."""
        self.get_document(doc_id)
        for path in (self._meta_path(doc_id), self._pdf_path(doc_id)):
            if path.exists():
                path.unlink()
        self.store.delete_document(doc_id)
        return True
