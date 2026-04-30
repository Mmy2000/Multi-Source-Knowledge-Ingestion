import hashlib
import logging
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models import Chunk, Document, DocumentVersion, IngestionJob
from app.services.chunking import chunk_text
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class IngestionPayload:
    title: str
    text: str
    source_type: str
    source_key: str
    mime_type: str | None
    metadata: dict


def checksum_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def checksum_text(text: str) -> str:
    return checksum_bytes(text.encode("utf-8"))


async def create_job(session: AsyncSession, source_type: str, source_key: str) -> IngestionJob:
    job = IngestionJob(source_type=source_type, source_key=source_key, status="queued")
    session.add(job)
    await session.commit()
    await session.refresh(job)
    return job


async def ingest_payload(
    job_id: UUID,
    payload: IngestionPayload,
    settings: Settings,
    session_factory,
) -> None:
    async with session_factory() as session:
        job = await session.get(IngestionJob, job_id)
        if not job:
            return
        try:
            job.status = "processing"
            await session.commit()
            document = await _upsert_document(session, payload, settings)
            job.document_id = document.id
            job.status = "completed"
            await session.commit()
        except Exception as exc:
            logger.exception("ingestion failed", extra={"job_id": str(job_id)})
            job.status = "failed"
            job.error = str(exc)
            await session.commit()


async def _upsert_document(session: AsyncSession, payload: IngestionPayload, settings: Settings) -> Document:
    embeddings = EmbeddingService(settings)
    vector_store = VectorStore(settings)
    checksum = checksum_text(payload.text)

    result = await session.execute(
        select(Document).where(
            Document.source_type == payload.source_type,
            Document.source_key == payload.source_key,
        )
    )
    document = result.scalar_one_or_none()
    if document and document.checksum == checksum:
        return document

    if document:
        document.current_version += 1
        document.checksum = checksum
        document.title = payload.title
        document.mime_type = payload.mime_type
        document.metadata_ = payload.metadata
        version = document.current_version
    else:
        document = Document(
            title=payload.title,
            source_type=payload.source_type,
            source_key=payload.source_key,
            mime_type=payload.mime_type,
            checksum=checksum,
            current_version=1,
            metadata_=payload.metadata,
        )
        session.add(document)
        await session.flush()
        version = 1

    session.add(
        DocumentVersion(
            document_id=document.id,
            version=version,
            checksum=checksum,
            text=payload.text,
            metadata_=payload.metadata,
        )
    )
    await session.execute(
        delete(Chunk).where(Chunk.document_id == document.id, Chunk.version == version)
    )

    chunks = chunk_text(payload.text, settings.chunk_size, settings.chunk_overlap)
    embedded = await embeddings.embed_texts([item.text for item in chunks])
    chunk_rows: list[Chunk] = []
    for item, embedding in zip(chunks, embedded, strict=False):
        row = Chunk(
            document_id=document.id,
            version=version,
            chunk_index=item.index,
            text=item.text,
            embedding=embedding,
            metadata_={**payload.metadata, "start": item.start, "end": item.end},
        )
        session.add(row)
        chunk_rows.append(row)
    await session.flush()

    await vector_store.upsert_chunks(
        ids=[row.id for row in chunk_rows],
        embeddings=[row.embedding for row in chunk_rows],
        documents=[row.text for row in chunk_rows],
        metadata=[
            {
                "document_id": str(row.document_id),
                "version": row.version,
                "chunk_index": row.chunk_index,
                "title": payload.title,
                "source_type": payload.source_type,
            }
            for row in chunk_rows
        ],
    )
    await session.commit()
    await session.refresh(document)
    return document


async def document_summaries(session: AsyncSession) -> list[tuple[Document, int]]:
    statement = (
        select(Document, func.count(Chunk.id))
        .outerjoin(
            Chunk,
            (Chunk.document_id == Document.id) & (Chunk.version == Document.current_version),
        )
        .group_by(Document.id)
        .order_by(Document.updated_at.desc())
    )
    rows = await session.execute(statement)
    return [(document, count) for document, count in rows.all()]
