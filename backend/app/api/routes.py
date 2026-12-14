"""FastAPI REST endpoints for ResearchMate AI."""

import json
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse

from app.comparison.paper_comparator import compare_papers
from app.core.config import settings
from app.core.security import validate_doc_id, validate_http_url, verify_optional_access_token
from app.generation.llm_client import is_llm_configured
from app.generation.rag_pipeline import (
    answer_question,
    explain_terminology,
    extract_insights,
    generate_structured_summary,
)
from app.models.schemas import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    ComparisonRequest,
    ComparisonResponse,
    ConversationSummary,
    DocumentDeleteResponse,
    DocumentListResponse,
    DocumentMetadata,
    ExperimentsDashboardResponse,
    HealthResponse,
    InsightsResponse,
    QueryRequest,
    QueryResponse,
    SettingsResponse,
    SettingsUpdateRequest,
    StructuredSummary,
    TerminologyRequest,
    TerminologyResponse,
)
from app.services.chat_service import ChatService
from app.services.document_service import DocumentService

router = APIRouter()
doc_service = DocumentService()
chat_service = ChatService(store=doc_service.store)


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    docs = doc_service.list_documents()
    return HealthResponse(
        status="ok",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        embedding_model=settings.EMBEDDING_MODEL,
        llm_provider=settings.LLM_PROVIDER,
        llm_configured=is_llm_configured(),
        documents_count=len(docs),
    )


@router.post(
    "/documents/upload",
    response_model=DocumentMetadata,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Documents"],
)
async def upload_document(file: UploadFile = File(...)) -> DocumentMetadata:
    content = await file.read()
    return doc_service.ingest_pdf(filename=file.filename or "upload.pdf", content=content)


@router.get(
    "/documents",
    response_model=DocumentListResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Documents"],
)
def list_documents() -> DocumentListResponse:
    docs = doc_service.list_documents()
    return DocumentListResponse(documents=docs, total=len(docs))


@router.get(
    "/documents/{doc_id}",
    response_model=DocumentMetadata,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Documents"],
)
def get_document(doc_id: str) -> DocumentMetadata:
    return doc_service.get_document(validate_doc_id(doc_id))


@router.get(
    "/documents/{doc_id}/file",
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Documents"],
)
def download_document_pdf(doc_id: str) -> FileResponse:
    safe_id = validate_doc_id(doc_id)
    pdf_path = doc_service.get_pdf_file_path(safe_id)
    meta = doc_service.get_document(safe_id)
    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=meta.filename,
    )


@router.delete(
    "/documents/{doc_id}",
    response_model=DocumentDeleteResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Documents"],
)
def delete_document(doc_id: str) -> DocumentDeleteResponse:
    safe_id = validate_doc_id(doc_id)
    deleted = doc_service.delete_document(safe_id)
    return DocumentDeleteResponse(
        doc_id=safe_id,
        deleted=deleted,
        message="Document and its vector index were deleted.",
    )


@router.post(
    "/rag/query",
    response_model=QueryResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["RAG"],
)
def rag_query(payload: QueryRequest) -> QueryResponse:
    if payload.doc_ids:
        payload.doc_ids = [validate_doc_id(did) for did in payload.doc_ids]
    if not doc_service.list_documents():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No documents uploaded yet. Please upload at least one PDF first.",
        )
    return answer_question(
        store=doc_service.store,
        question=payload.question,
        doc_ids=payload.doc_ids,
        top_k=payload.top_k,
        retrieval_mode=payload.retrieval_mode,
        include_debug=payload.include_debug,
    )


@router.post(
    "/chat",
    response_model=ChatResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Chat"],
)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    if payload.doc_ids:
        payload.doc_ids = [validate_doc_id(did) for did in payload.doc_ids]
    if payload.conversation_id:
        payload.conversation_id = validate_doc_id(payload.conversation_id)
    if not doc_service.list_documents():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No documents uploaded yet. Please upload at least one PDF first.",
        )
    return chat_service.send_message(payload)


@router.get(
    "/chat/conversations",
    response_model=List[ConversationSummary],
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Chat"],
)
def list_conversations() -> List[ConversationSummary]:
    return chat_service.list_conversations()


@router.get(
    "/chat/conversations/{conversation_id}",
    response_model=List[ChatMessage],
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Chat"],
)
def get_conversation(conversation_id: str) -> List[ChatMessage]:
    return chat_service.get_history(validate_doc_id(conversation_id))


@router.post(
    "/documents/{doc_id}/summary",
    response_model=StructuredSummary,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Intelligence"],
)
def summarize_document(doc_id: str) -> StructuredSummary:
    doc = doc_service.get_document(validate_doc_id(doc_id))
    return generate_structured_summary(store=doc_service.store, doc=doc)


@router.post(
    "/documents/{doc_id}/insights",
    response_model=InsightsResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Intelligence"],
)
def document_insights(doc_id: str) -> InsightsResponse:
    doc = doc_service.get_document(validate_doc_id(doc_id))
    return extract_insights(store=doc_service.store, doc=doc)


@router.post(
    "/terminology/explain",
    response_model=TerminologyResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Intelligence"],
)
def explain_term(payload: TerminologyRequest) -> TerminologyResponse:
    safe_doc_id = validate_doc_id(payload.doc_id) if payload.doc_id else None
    if not doc_service.list_documents():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload a paper first to explain terminology in context.",
        )
    return explain_terminology(
        store=doc_service.store,
        term=payload.term,
        doc_id=safe_doc_id,
    )


@router.post(
    "/compare",
    response_model=ComparisonResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Comparison"],
)
def compare_documents(payload: ComparisonRequest) -> ComparisonResponse:
    safe_ids = [validate_doc_id(did) for did in payload.doc_ids]
    papers = [doc_service.get_document(did) for did in safe_ids]
    return compare_papers(store=doc_service.store, papers=papers)


@router.get("/experiments/results", response_model=ExperimentsDashboardResponse, tags=["Evaluation"])
def get_experiment_results() -> ExperimentsDashboardResponse:
    """Return actual recorded experiment results from evaluation/results/."""
    # Resolve repo root (backend/app/api/routes.py -> 3 levels up is backend, 4 is repo root)
    repo_root = Path(__file__).resolve().parents[3]
    results_dir = repo_root / "evaluation" / "results"
    dataset_path = repo_root / "evaluation" / "datasets" / "eval_dataset.json"

    experiments = []
    if results_dir.exists():
        for file in sorted(results_dir.glob("*.json")):
            try:
                experiments.append(json.loads(file.read_text(encoding="utf-8")))
            except Exception:
                continue

    dataset_info = {"loaded": False, "num_papers": 0, "num_questions": 0}
    if dataset_path.exists():
        try:
            ds = json.loads(dataset_path.read_text(encoding="utf-8"))
            dataset_info = {
                "loaded": True,
                "name": ds.get("name", "ResearchMate Eval Dataset"),
                "num_papers": len(ds.get("papers", [])),
                "num_questions": len(ds.get("questions", [])),
                "splits": ds.get("splits", {}),
            }
        except Exception:
            pass

    return ExperimentsDashboardResponse(experiments=experiments, dataset_info=dataset_info)


@router.get(
    "/settings",
    response_model=SettingsResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Settings"],
)
def get_settings() -> SettingsResponse:
    return SettingsResponse(
        embedding_model=settings.EMBEDDING_MODEL,
        chunk_size_tokens=settings.CHUNK_SIZE_TOKENS,
        chunk_overlap_tokens=settings.CHUNK_OVERLAP_TOKENS,
        default_top_k=settings.DEFAULT_TOP_K,
        enable_reranker=settings.ENABLE_RERANKER,
        llm_provider=settings.LLM_PROVIDER,
        llm_configured=is_llm_configured(),
        openai_base_url=settings.OPENAI_BASE_URL,
        openai_model=settings.OPENAI_MODEL,
        gemini_model=settings.GEMINI_MODEL,
        hf_model=settings.HF_MODEL,
        max_file_size_mb=settings.MAX_FILE_SIZE_MB,
    )


@router.put(
    "/settings",
    response_model=SettingsResponse,
    dependencies=[Depends(verify_optional_access_token)],
    tags=["Settings"],
)
def update_settings(payload: SettingsUpdateRequest) -> SettingsResponse:
    updates = payload.model_dump(exclude_none=True)
    if "openai_base_url" in updates:
        updates["openai_base_url"] = validate_http_url(updates["openai_base_url"])
    for field_name, value in updates.items():
        attr = field_name.upper()
        if hasattr(settings, attr):
            setattr(settings, attr, value)
    return get_settings()
