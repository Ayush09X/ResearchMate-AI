"""Modular FAISS vector store with separate per-document chunk metadata persistence."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple
import faiss
import numpy as np

from app.core.config import settings
from app.core.security import safe_join
from app.embeddings.embedder import embed_query, embed_texts
from app.models.schemas import ChunkRecord


@dataclass
class ScoredChunk:
    chunk: ChunkRecord
    score: float
    method: str


class FaissDocumentStore:
    """Stores one FAISS IndexFlatIP and one JSON chunk file per uploaded document."""

    def __init__(self, indexes_dir: Optional[Path] = None) -> None:
        self.indexes_dir = indexes_dir or settings.indexes_dir
        self.indexes_dir.mkdir(parents=True, exist_ok=True)

    def _index_path(self, doc_id: str) -> Path:
        return safe_join(self.indexes_dir, f"{doc_id}.faiss")

    def _chunks_path(self, doc_id: str) -> Path:
        return safe_join(self.indexes_dir, f"{doc_id}_chunks.json")

    def add_document_chunks(
        self, doc_id: str, chunks: List[ChunkRecord], model_name: str
    ) -> None:
        """Embed chunks and persist both the FAISS index and chunk metadata."""
        if not chunks:
            return
        texts = [c.text for c in chunks]
        vectors = embed_texts(texts, model_name=model_name)
        dim = vectors.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(vectors)

        faiss.write_index(index, str(self._index_path(doc_id)))
        serialized = [c.model_dump(mode="json") for c in chunks]
        self._chunks_path(doc_id).write_text(
            json.dumps(serialized, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_chunks(self, doc_id: str) -> List[ChunkRecord]:
        """Load chunk metadata for a given document ID."""
        path = self._chunks_path(doc_id)
        if not path.exists():
            return []
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [ChunkRecord(**item) for item in raw]

    def load_all_chunks(self, doc_ids: Optional[List[str]] = None) -> List[ChunkRecord]:
        """Load chunks across specified documents (or all indexed documents)."""
        target_ids = doc_ids or self.list_indexed_doc_ids()
        all_chunks: List[ChunkRecord] = []
        for doc_id in target_ids:
            all_chunks.extend(self.load_chunks(doc_id))
        return all_chunks

    def list_indexed_doc_ids(self) -> List[str]:
        """Return all document IDs that currently have a saved chunk file."""
        ids = []
        for path in self.indexes_dir.glob("*_chunks.json"):
            ids.append(path.name.removesuffix("_chunks.json"))
        return sorted(ids)

    def delete_document(self, doc_id: str) -> None:
        """Remove a document's FAISS index and chunk metadata."""
        for path in (self._index_path(doc_id), self._chunks_path(doc_id)):
            if path.exists():
                path.unlink()

    def search_dense(
        self,
        query: str,
        model_name: str,
        doc_ids: Optional[List[str]] = None,
        top_k: int = 5,
    ) -> List[ScoredChunk]:
        """Search FAISS indexes using cosine similarity (inner product on normalized vectors)."""
        target_ids = doc_ids or self.list_indexed_doc_ids()
        if not target_ids:
            return []

        q_vec = embed_query(query, model_name=model_name).reshape(1, -1)
        candidates: List[Tuple[float, ChunkRecord]] = []

        for doc_id in target_ids:
            idx_path = self._index_path(doc_id)
            if not idx_path.exists():
                continue
            chunks = self.load_chunks(doc_id)
            if not chunks:
                continue

            index = faiss.read_index(str(idx_path))
            if index.d != q_vec.shape[1]:
                # Model dimension mismatch if user changed embedding model after indexing
                continue
            k = min(top_k, len(chunks))
            scores, indices = index.search(q_vec, k)
            for score, chunk_idx in zip(scores[0], indices[0]):
                if 0 <= chunk_idx < len(chunks):
                    candidates.append((float(score), chunks[chunk_idx]))

        candidates.sort(key=lambda item: item[0], reverse=True)
        return [
            ScoredChunk(chunk=chunk, score=round(score, 4), method="dense")
            for score, chunk in candidates[:top_k]
        ]
