from app.core.config import Settings
from app.services.ai.LLMStrategy import EmbeddingStrategy, LLMStrategy
from openai import AsyncOpenAI
import httpx

class GeminiStrategy(LLMStrategy):
    def __init__(self, settings: Settings) -> None:
        self._model = settings.gemini_chat_model
        self._client = AsyncOpenAI(
            api_key=settings.gemini_api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )

    def model_name(self) -> str:
        return self._model

    def provider_name(self) -> str:
        return "gemini"

    async def complete(self, system: str, user: str, temperature: float) -> str:
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
        )
        return response.choices[0].message.content or ""
    
class GeminiEmbeddingStrategy(EmbeddingStrategy):
    def __init__(self, settings: Settings) -> None:
        self._model = settings.gemini_embedding_model
        self._client = AsyncOpenAI(
            api_key=settings.gemini_api_key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )

    def provider_name(self) -> str:
        return "gemini"

    def dimensions(self) -> int:
        return 768

    async def embed(self, texts: list[str]) -> list[list[float]]:
        response = await self._client.embeddings.create(
            model=self._model,
            input=texts,
        )
        return [item.embedding for item in response.data]