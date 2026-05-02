import math

from app.services.ai.ExtractiveStrategy import LocalEmbeddingStrategy
from app.services.ai.GeminiStrategy import GeminiEmbeddingStrategy
from app.services.ai.LLMStrategy import EmbeddingStrategy
from app.services.ai.OpenAIStrategy import OpenAIEmbeddingStrategy

from app.core.config import Settings

def build_embedding_strategy(settings: Settings) -> EmbeddingStrategy:
    """Priority: OpenAI → Gemini → Local fallback."""
    if settings.openai_api_key:
        return OpenAIEmbeddingStrategy(settings)
    if settings.gemini_api_key:
        return GeminiEmbeddingStrategy(settings)
    return LocalEmbeddingStrategy()

class EmbeddingService:
    def __init__(self, settings: Settings) -> None:
        self.strategy = build_embedding_strategy(settings)

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return await self.strategy.embed(texts)

    @property
    def provider(self) -> str:
        return self.strategy.provider_name()

    @property
    def vector_dimensions(self) -> int:
        return self.strategy.dimensions()


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    size = min(len(a), len(b))
    return sum(a[i] * b[i] for i in range(size)) / (
        math.sqrt(sum(v * v for v in a[:size]))
        * math.sqrt(sum(v * v for v in b[:size]))
        or 1.0
    )
