"""Persistent multi-turn research chat service."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from app.core.config import settings
from app.core.security import safe_join
from app.generation.rag_pipeline import answer_question
from app.models.schemas import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    ConversationSummary,
)
from app.retrieval.vector_store import FaissDocumentStore


class ChatService:
    """Stores grounded research conversations as JSON files."""

    def __init__(self, store: Optional[FaissDocumentStore] = None) -> None:
        self.store = store or FaissDocumentStore()

    def _conv_path(self, conversation_id: str) -> Path:
        return safe_join(settings.conversations_dir, f"{conversation_id}.json")

    def list_conversations(self) -> List[ConversationSummary]:
        summaries: List[ConversationSummary] = []
        for path in settings.conversations_dir.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                messages = [ChatMessage(**m) for m in data.get("messages", [])]
                title = data.get("title") or (messages[0].content[:60] if messages else "New Research Chat")
                summaries.append(
                    ConversationSummary(
                        conversation_id=data["conversation_id"],
                        title=title,
                        message_count=len(messages),
                        updated_at=datetime.fromisoformat(data["updated_at"]),
                    )
                )
            except Exception:
                continue
        summaries.sort(key=lambda s: s.updated_at, reverse=True)
        return summaries

    def get_history(self, conversation_id: str) -> List[ChatMessage]:
        path = self._conv_path(conversation_id)
        if not path.exists():
            return []
        data = json.loads(path.read_text(encoding="utf-8"))
        return [ChatMessage(**m) for m in data.get("messages", [])]

    def send_message(self, request: ChatRequest) -> ChatResponse:
        conv_id = request.conversation_id or uuid.uuid4().hex[:12]
        history = self.get_history(conv_id)

        rag_result = answer_question(
            store=self.store,
            question=request.message,
            doc_ids=request.doc_ids,
            top_k=request.top_k,
            retrieval_mode=request.retrieval_mode,
            history=history,
        )

        user_msg = ChatMessage(role="user", content=request.message)
        assistant_msg = ChatMessage(
            role="assistant",
            content=rag_result.answer,
            citations=rag_result.citations,
        )
        updated_history = history + [user_msg, assistant_msg]

        payload = {
            "conversation_id": conv_id,
            "title": updated_history[0].content[:60],
            "updated_at": datetime.utcnow().isoformat(),
            "messages": [m.model_dump(mode="json") for m in updated_history],
        }
        self._conv_path(conv_id).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        return ChatResponse(
            conversation_id=conv_id,
            reply=rag_result.answer,
            grounded=rag_result.grounded,
            insufficient_evidence=rag_result.insufficient_evidence,
            llm_used=rag_result.llm_used,
            citations=rag_result.citations,
            history=updated_history,
        )
