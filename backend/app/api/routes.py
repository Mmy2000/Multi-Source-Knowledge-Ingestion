from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import Settings, get_settings
from app.db.session import AsyncSessionLocal, get_session
from app.models import Chunk, Document, IngestionJob, Insight
from app.schemas import (
    ChunkPreview,
    DocumentDetail,
    DocumentSummary,
    IngestSourceRequest,
    IngestionJobResponse,
    InsightResponse,
    QueryRequest,
    QueryResponse,
    SourceCitation,
)
from app.services.extraction import UnsupportedFileType, extract_text
from app.services.ingestion import IngestionPayload, create_job, document_summaries, ingest_payload
from app.services.insights import refresh_insights
from app.services.llm import AnswerService
from app.services.retrieval import retrieve_chunks

router = APIRouter()


@router.post("/ingest/files", response_model=list[IngestionJobResponse])
async def ingest_files(
    background_tasks: BackgroundTasks,
    files: Annotated[list[UploadFile], File()],
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> list[IngestionJob]:
    jobs: list[IngestionJob] = []
    for file in files:
        content = await file.read()
        try:
            text, mime_type = extract_text(file.filename or "upload", content)
        except UnsupportedFileType as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not text.strip():
            raise HTTPException(status_code=400, detail=f"{file.filename} did not contain extractable text")
        job = await create_job(session, "file", file.filename or "upload")
        payload = IngestionPayload(
            title=file.filename or "Untitled upload",
            text=text,
            source_type="file",
            source_key=file.filename or str(job.id),
            mime_type=mime_type,
            metadata={"filename": file.filename, "size": len(content)},
        )
        background_tasks.add_task(ingest_payload, job.id, payload, settings, AsyncSessionLocal)
        jobs.append(job)
    return jobs


@router.post("/ingest/source", response_model=list[IngestionJobResponse])
async def ingest_source(
    request: IngestSourceRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> list[IngestionJob]:
    jobs: list[IngestionJob] = []
    for record in request.records:
        job = await create_job(session, record.source_type, record.source_key)
        payload = IngestionPayload(
            title=record.title,
            text=record.text,
            source_type=record.source_type,
            source_key=record.source_key,
            mime_type="application/json",
            metadata=record.metadata,
        )
        background_tasks.add_task(ingest_payload, job.id, payload, settings, AsyncSessionLocal)
        jobs.append(job)
    return jobs


@router.get("/docs", response_model=list[DocumentSummary])
async def list_docs(session: AsyncSession = Depends(get_session)) -> list[DocumentSummary]:
    return [_summary(document, chunk_count) for document, chunk_count in await document_summaries(session)]


@router.get("/docs/{document_id}", response_model=DocumentDetail)
async def get_doc(document_id: UUID, session: AsyncSession = Depends(get_session)) -> DocumentDetail:
    row = await session.execute(
        select(Document)
        .options(selectinload(Document.chunks))
        .where(Document.id == document_id)
    )
    document = row.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    chunks = [
        chunk for chunk in document.chunks if chunk.version == document.current_version
    ]
    detail = _summary(document, len(chunks)).model_dump()
    detail["chunks"] = [
        ChunkPreview(
            id=chunk.id,
            chunk_index=chunk.chunk_index,
            text=chunk.text,
            metadata=chunk.metadata_,
        )
        for chunk in sorted(chunks, key=lambda item: item.chunk_index)
    ]
    return DocumentDetail(**detail)


@router.post("/ai/query", response_model=QueryResponse)
async def query_ai(
    request: QueryRequest,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> QueryResponse:
    chunks = await retrieve_chunks(session, request.question, settings, request.top_k or settings.top_k)
    answer, confidence, reasoning = await AnswerService(settings).answer(request.question, chunks)
    sources = [
        SourceCitation(
            document_id=item.chunk.document_id,
            chunk_id=item.chunk.id,
            title=item.chunk.document.title,
            source_type=item.chunk.document.source_type,
            score=round(item.score, 3),
            snippet=item.chunk.text[:500],
            metadata=item.chunk.metadata_,
        )
        for item in chunks
    ]
    return QueryResponse(
        answer=answer,
        sources=sources,
        confidence=confidence,
        reasoning=reasoning if request.include_reasoning else None,
    )


@router.get("/ai/insights", response_model=list[InsightResponse])
async def get_insights(
    refresh: bool = False,
    session: AsyncSession = Depends(get_session),
) -> list[Insight]:
    if refresh:
        return await refresh_insights(session)
    rows = await session.execute(select(Insight).order_by(Insight.created_at.desc()).limit(20))
    insights = list(rows.scalars().all())
    if insights:
        return insights
    return await refresh_insights(session)


@router.get("/jobs/{job_id}", response_model=IngestionJobResponse)
async def get_job(job_id: UUID, session: AsyncSession = Depends(get_session)) -> IngestionJob:
    job = await session.get(IngestionJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


def _summary(document: Document, chunk_count: int) -> DocumentSummary:
    return DocumentSummary(
        id=document.id,
        title=document.title,
        source_type=document.source_type,
        source_key=document.source_key,
        mime_type=document.mime_type,
        checksum=document.checksum,
        current_version=document.current_version,
        metadata=document.metadata_,
        created_at=document.created_at,
        updated_at=document.updated_at,
        chunk_count=chunk_count,
    )
