

from abc import ABC, abstractmethod


class LLMStrategy(ABC):
    @abstractmethod
    async def complete(self, system: str, user: str, temperature: float) -> str: ...

    @abstractmethod
    def model_name(self) -> str: ...

    @abstractmethod
    def provider_name(self) -> str: ...


class EmbeddingStrategy(ABC):
    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]: ...

    @abstractmethod
    def provider_name(self) -> str: ...

    @abstractmethod
    def dimensions(self) -> int: ...