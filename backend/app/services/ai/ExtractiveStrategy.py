from app.services.ai.LLMStrategy import EmbeddingStrategy, LLMStrategy
import hashlib
import math

class ExtractiveStrategy(LLMStrategy):
    """No-API fallback — pulls the best matching chunk directly."""

    def model_name(self) -> str:
        return "extractive"

    def provider_name(self) -> str:
        return "none"

    async def complete(self, system: str, user: str, temperature: float) -> str:
        # Not used directly — AnswerService bypasses complete() for extractive.
        raise NotImplementedError
    

class LocalEmbeddingStrategy(EmbeddingStrategy):
    """Deterministic hash-based fallback — no API key required."""

    def provider_name(self) -> str:
        return "local"

    def dimensions(self) -> int:
        return 256

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._hash_embed(text) for text in texts]

    def _hash_embed(self, text: str, dimensions: int = 256) -> list[float]:
        vector = [0.0] * dimensions
        tokens = [token.strip(".,:;!?()[]{}\"'").lower() for token in text.split()]
        for token in tokens:
            if not token:
                continue
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [v / norm for v in vector]