from app.core.config import Settings
from app.services.ai.LLMStrategy import EmbeddingStrategy, LLMStrategy
from openai import AsyncOpenAI


class OpenAIStrategy(LLMStrategy):
    def __init__(self, settings: Settings) -> None:
        self._model = settings.openai_chat_model
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    def model_name(self) -> str:
        return self._model

    def provider_name(self) -> str:
        return "openai"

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
    
class OpenAIEmbeddingStrategy(EmbeddingStrategy):
    def __init__(self, settings: Settings) -> None:
        self._model = settings.openai_embedding_model
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    def provider_name(self) -> str:
        return "openai"

    def dimensions(self) -> int:
        return 1536  # text-embedding-3-small default

    async def embed(self, texts: list[str]) -> list[list[float]]:
        response = await self._client.embeddings.create(
            model=self._model,
            input=texts,
        )
        return [item.embedding for item in response.data]