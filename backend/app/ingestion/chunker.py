"""Page-aware text chunking with configurable token window and overlap."""

import re
from typing import List

from app.models.schemas import ChunkRecord, PageContent


def estimate_tokens(text: str) -> int:
    """Estimate token count using word/punctuation splitting (~1.3x words for English)."""
    words = re.findall(r"\S+", text)
    return max(1, int(len(words) * 1.3)) if words else 0


def _split_into_sentences(text: str) -> List[str]:
    """Split text into sentences so chunks avoid cutting mid-sentence where possible."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip()]


def chunk_pages(
    doc_id: str,
    filename: str,
    pages: List[PageContent],
    chunk_size_tokens: int = 512,
    chunk_overlap_tokens: int = 64,
) -> List[ChunkRecord]:
    """Create overlapping chunks per page so every chunk retains an exact page citation."""
    chunks: List[ChunkRecord] = []
    global_idx = 0

    # Convert approximate token budgets to word budgets (1 token ~ 0.75 words)
    max_words = max(40, int(chunk_size_tokens * 0.75))
    overlap_words = max(0, min(max_words // 2, int(chunk_overlap_tokens * 0.75)))

    for page in pages:
        if not page.text.strip():
            continue

        sentences = _split_into_sentences(page.text)
        current_words: List[str] = []

        for sentence in sentences:
            s_words = sentence.split()
            if not s_words:
                continue

            # Handle an unusually long single sentence by slicing it directly
            if len(s_words) > max_words:
                if current_words:
                    chunk_text = " ".join(current_words)
                    chunks.append(
                        ChunkRecord(
                            chunk_id=f"{doc_id}_p{page.page_number}_c{global_idx}",
                            doc_id=doc_id,
                            filename=filename,
                            page_number=page.page_number,
                            chunk_index=global_idx,
                            token_count=estimate_tokens(chunk_text),
                            text=chunk_text,
                        )
                    )
                    global_idx += 1
                    current_words = []

                step = max(1, max_words - overlap_words)
                for start in range(0, len(s_words), step):
                    part = " ".join(s_words[start : start + max_words])
                    chunks.append(
                        ChunkRecord(
                            chunk_id=f"{doc_id}_p{page.page_number}_c{global_idx}",
                            doc_id=doc_id,
                            filename=filename,
                            page_number=page.page_number,
                            chunk_index=global_idx,
                            token_count=estimate_tokens(part),
                            text=part,
                        )
                    )
                    global_idx += 1
                continue

            if len(current_words) + len(s_words) > max_words and current_words:
                chunk_text = " ".join(current_words)
                chunks.append(
                    ChunkRecord(
                        chunk_id=f"{doc_id}_p{page.page_number}_c{global_idx}",
                        doc_id=doc_id,
                        filename=filename,
                        page_number=page.page_number,
                        chunk_index=global_idx,
                        token_count=estimate_tokens(chunk_text),
                        text=chunk_text,
                    )
                )
                global_idx += 1
                current_words = current_words[-overlap_words:] if overlap_words > 0 else []

            current_words.extend(s_words)

        if current_words:
            chunk_text = " ".join(current_words)
            chunks.append(
                ChunkRecord(
                    chunk_id=f"{doc_id}_p{page.page_number}_c{global_idx}",
                    doc_id=doc_id,
                    filename=filename,
                    page_number=page.page_number,
                    chunk_index=global_idx,
                    token_count=estimate_tokens(chunk_text),
                    text=chunk_text,
                )
            )
            global_idx += 1

    return chunks
