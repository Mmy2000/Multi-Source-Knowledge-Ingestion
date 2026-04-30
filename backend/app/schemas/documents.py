from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ExternalRecord(BaseModel):
    source_type: str = Field(pattern="^(slack|notion|external)$")
    source_key: str
    title: str
    text: str
    metadata: dict = Field(default_factory=dict)


class IngestSourceRequest(BaseModel):
    records: list[ExternalRecord]


class IngestionJobResponse(BaseModel):
    id: UUID
    status: str
    source_type: str
    source_key: str
    document_id: UUID | None = None
    error: str | None = None

    model_config = {"from_attributes": True}


class DocumentSummary(BaseModel):
    id: UUID
    title: str
    source_type: str
    source_key: str
    mime_type: str | None = None
    checksum: str
    current_version: int
    metadata: dict
    created_at: datetime
    updated_at: datetime
    chunk_count: int = 0


class ChunkPreview(BaseModel):
    id: UUID
    chunk_index: int
    text: str
    metadata: dict


class DocumentDetail(DocumentSummary):
    chunks: list[ChunkPreview] = Field(default_factory=list)


class QueryRequest(BaseModel):
    question: str = Field(min_length=3)
    top_k: int | None = Field(default=None, ge=1, le=20)
    include_reasoning: bool = False


class SourceCitation(BaseModel):
    document_id: UUID
    chunk_id: UUID
    title: str
    source_type: str
    score: float
    snippet: str
    metadata: dict = Field(default_factory=dict)


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    confidence: float
    reasoning: str | None = None


class InsightResponse(BaseModel):
    id: UUID
    category: str
    title: str
    summary: str
    source_document_ids: list[str]
    confidence: int
    created_at: datetime

    model_config = {"from_attributes": True}
