"""Lightweight CPU-friendly Sentence Transformers embedding wrapper."""

import os
from functools import lru_cache
from typing import List
import numpy as np

# Prevent Windows hf-xet stalls and symlink warnings when downloading HF models
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=3)
def load_embedding_model(model_name: str) -> SentenceTransformer:
    """Load and cache a SentenceTransformer model on CPU."""
    return SentenceTransformer(model_name, device="cpu")


def embed_texts(texts: List[str], model_name: str) -> np.ndarray:
    """Generate L2-normalized float32 embeddings so inner product equals cosine similarity."""
    if not texts:
        return np.empty((0, 0), dtype=np.float32)
    model = load_embedding_model(model_name)
    vectors = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=False,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    return np.asarray(vectors, dtype=np.float32)


def embed_query(query: str, model_name: str) -> np.ndarray:
    """Embed a single query string into a 1D normalized float32 vector."""
    if "bge" in model_name.lower():
        query = f"Represent this sentence for searching relevant passages: {query}"
    vectors = embed_texts([query], model_name=model_name)
    return vectors[0]
