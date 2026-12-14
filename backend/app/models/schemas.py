"""Pydantic request and response schemas for ResearchMate AI."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    embedding_model: str
    llm_provider: str
    llm_configured: bool
    documents_count: int


class PageContent(BaseModel):
    page_number: int
    text: str
    char_count: int


class DocumentMetadata(BaseModel):
    doc_id: str
    filename: str
    title: str
    page_count: int
    total_chars: int
    chunk_count: int
    embedding_model: str
    chunk_size_tokens: int
    processing_time_ms: float
    uploaded_at: datetime
    is_scanned: bool = False
    pages_preview: List[PageContent] = Field(default_factory=list)


class DocumentListResponse(BaseModel):
    documents: List[DocumentMetadata]
    total: int


class DocumentDeleteResponse(BaseModel):
    doc_id: str
    deleted: bool
    message: str


class ChunkRecord(BaseModel):
    chunk_id: str
    doc_id: str
    filename: str
    page_number: int
    chunk_index: int
    token_count: int
    text: str


class Citation(BaseModel):
    evidence_id: str = ""
    doc_id: str
    filename: str
    page_number: int
    chunk_id: str
    score: float
    retrieval_method: str
    snippet: str


class RetrievalDebugItem(BaseModel):
    evidence_id: str
    chunk_id: str
    page_number: int
    rank: int
    score: float
    retrieval_method: str


RetrievalMode = Literal["dense", "bm25", "hybrid", "hybrid_rerank"]


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)
    doc_ids: Optional[List[str]] = None
    top_k: Optional[int] = Field(default=None, ge=1, le=20)
    retrieval_mode: RetrievalMode = "hybrid"
    include_debug: bool = False


class QueryResponse(BaseModel):
    question: str
    answer: str
    grounded: bool
    citations_validated: bool = False
    insufficient_evidence: bool
    llm_used: bool
    llm_provider: str
    retrieval_mode: str
    retrieval_latency_ms: float
    generation_latency_ms: float
    citations: List[Citation]
    debug_trace: Optional[List[RetrievalDebugItem]] = None


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    citations: List[Citation] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str = Field(..., min_length=1, max_length=2000)
    doc_ids: Optional[List[str]] = None
    top_k: Optional[int] = Field(default=None, ge=1, le=20)
    retrieval_mode: RetrievalMode = "hybrid"


class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    grounded: bool
    insufficient_evidence: bool
    llm_used: bool
    citations: List[Citation]
    history: List[ChatMessage]


class ConversationSummary(BaseModel):
    conversation_id: str
    title: str
    message_count: int
    updated_at: datetime


class SummarySection(BaseModel):
    section: str
    content: str
    supporting_pages: List[int] = Field(default_factory=list)
    available: bool = True


class StructuredSummary(BaseModel):
    doc_id: str
    filename: str
    llm_used: bool
    sections: List[SummarySection]


class TerminologyRequest(BaseModel):
    term: str = Field(..., min_length=1, max_length=200)
    doc_id: Optional[str] = None


class TerminologyResponse(BaseModel):
    term: str
    simple_explanation: str
    technical_explanation: str
    example: str
    paper_context: str
    supporting_pages: List[int]
    citations: List[Citation]
    llm_used: bool


class InsightsResponse(BaseModel):
    doc_id: str
    filename: str
    important_findings: List[str]
    technical_concepts: List[str]
    algorithms: List[str]
    datasets: List[str]
    evaluation_metrics: List[str]
    limitations: List[str]
    research_gaps: List[str]
    supporting_pages: Dict[str, List[int]]
    llm_used: bool


class ComparisonRequest(BaseModel):
    doc_ids: List[str] = Field(..., min_length=2, max_length=4)


class ComparisonDimension(BaseModel):
    dimension: str
    paper_entries: Dict[str, str]
    citations: List[Citation]


class ComparisonResponse(BaseModel):
    papers: List[DocumentMetadata]
    dimensions: List[ComparisonDimension]
    llm_used: bool


class SettingsResponse(BaseModel):
    embedding_model: str
    chunk_size_tokens: int
    chunk_overlap_tokens: int
    default_top_k: int
    enable_reranker: bool
    llm_provider: str
    llm_configured: bool
    openai_base_url: str
    openai_model: str
    gemini_model: str
    hf_model: str
    max_file_size_mb: int


class SettingsUpdateRequest(BaseModel):
    embedding_model: Optional[str] = None
    chunk_size_tokens: Optional[int] = Field(default=None, ge=128, le=2048)
    chunk_overlap_tokens: Optional[int] = Field(default=None, ge=0, le=512)
    default_top_k: Optional[int] = Field(default=None, ge=1, le=20)
    enable_reranker: Optional[bool] = None
    llm_provider: Optional[Literal["none", "openai_compatible", "gemini", "huggingface"]] = None
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    openai_model: Optional[str] = None
    gemini_api_key: Optional[str] = None
    gemini_model: Optional[str] = None
    hf_api_token: Optional[str] = None
    hf_model: Optional[str] = None


class ExperimentsDashboardResponse(BaseModel):
    experiments: List[Dict[str, Any]]
    dataset_info: Dict[str, Any]
