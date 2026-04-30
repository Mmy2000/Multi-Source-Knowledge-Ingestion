from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.config import Settings
from app.models import Chunk
from app.services.embeddings import EmbeddingService, cosine_similarity
from app.services.vector_store import VectorStore


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: Chunk
    score: float


async def retrieve_chunks(
    session: AsyncSession,
    question: str,
    settings: Settings,
    limit: int,
) -> list[RetrievedChunk]:
    embedding_service = EmbeddingService(settings)
    vector_store = VectorStore(settings)
    query_embedding = (await embedding_service.embed_texts([question]))[0]

    vector_matches = await vector_store.query(query_embedding, limit * 2)
    if vector_matches:
        ids = [match.chunk_id for match in vector_matches]
        chunks = await _chunks_by_ids(session, ids)
        score_by_id = {match.chunk_id: match.score for match in vector_matches}
        return sorted(
            [RetrievedChunk(chunk=chunk, score=score_by_id.get(chunk.id, 0.0)) for chunk in chunks],
            key=lambda item: item.score,
            reverse=True,
        )[:limit]

    candidates = await _keyword_candidates(session, question)
    scored = [
        RetrievedChunk(
            chunk=chunk,
            score=max(cosine_similarity(query_embedding, chunk.embedding), keyword_score(question, chunk.text)),
        )
        for chunk in candidates
    ]
    return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]


async def _chunks_by_ids(session: AsyncSession, ids: list[UUID]) -> list[Chunk]:
    rows = await session.execute(
        select(Chunk).options(joinedload(Chunk.document)).where(Chunk.id.in_(ids))
    )
    return list(rows.scalars().all())


async def _keyword_candidates(session: AsyncSession, question: str) -> list[Chunk]:
    terms = [term.lower() for term in question.split() if len(term) > 2][:8]
    filters = [Chunk.text.ilike(f"%{term}%") for term in terms]
    statement = select(Chunk).options(joinedload(Chunk.document)).limit(80)
    if filters:
        statement = statement.where(or_(*filters))
    rows = await session.execute(statement)
    chunks = list(rows.scalars().all())
    if chunks:
        return chunks
    rows = await session.execute(select(Chunk).options(joinedload(Chunk.document)).limit(80))
    return list(rows.scalars().all())


def keyword_score(question: str, text: str) -> float:
    terms = {term.strip(".,:;!?").lower() for term in question.split() if len(term) > 2}
    if not terms:
        return 0.0
    text_lower = text.lower()
    hits = sum(1 for term in terms if term in text_lower)
    return hits / len(terms)
