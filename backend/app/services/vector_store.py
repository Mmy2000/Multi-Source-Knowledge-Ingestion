import logging
from dataclasses import dataclass
from uuid import UUID

import chromadb

from app.core.config import Settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class VectorMatch:
    chunk_id: UUID
    score: float


class VectorStore:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.collection = None
        if settings.enable_chroma:
            try:
                client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
                self.collection = client.get_or_create_collection(settings.chroma_collection)
            except Exception as exc:  # pragma: no cover - depends on external service
                logger.warning("Chroma unavailable; falling back to SQL search", extra={"error": str(exc)})

    async def upsert_chunks(
        self,
        ids: list[UUID],
        embeddings: list[list[float]],
        documents: list[str],
        metadata: list[dict],
    ) -> None:
        if not self.collection or not ids:
            return
        self.collection.upsert(
            ids=[str(item) for item in ids],
            embeddings=embeddings,
            documents=documents,
            metadatas=metadata,
        )

    async def query(self, embedding: list[float], limit: int) -> list[VectorMatch]:
        if not self.collection:
            return []
        results = self.collection.query(query_embeddings=[embedding], n_results=limit)
        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]
        matches: list[VectorMatch] = []
        for chunk_id, distance in zip(ids, distances, strict=False):
            matches.append(VectorMatch(chunk_id=UUID(chunk_id), score=max(0.0, 1.0 - float(distance))))
        return matches
