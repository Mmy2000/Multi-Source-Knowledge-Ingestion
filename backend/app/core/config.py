from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Knowledge Copilot API"
    environment: str = "development"
    database_url: str = Field(
        default="postgresql+asyncpg://knowledge:knowledge@postgres:5432/knowledge"
    )
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    openai_api_key: str | None = None
    openai_embedding_model: str = "text-embedding-3-small"
    openai_chat_model: str = "gpt-4.1-mini"
    gemini_api_key: str = ""
    gemini_chat_model: str = "gemini-3-flash-preview"
    gemini_embedding_model: str = "gemini-embedding-2"
    chroma_host: str = "chroma"
    chroma_port: int = 8000
    chroma_collection: str = "knowledge_chunks"
    enable_chroma: bool = True
    chunk_size: int = 900
    chunk_overlap: int = 140
    top_k: int = 8
    rate_limit_per_minute: int = 90

    model_config = SettingsConfigDict(env_file="infra/.env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
