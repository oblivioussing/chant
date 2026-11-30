from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    internal_api_token: str = ""

    dashvector_api_key: str = ""
    dashvector_endpoint: str = ""
    dashvector_collection: str = "chant_documents"
    dashvector_dimensions: int = Field(default=1024, ge=1)

    embedding_api_key: str = ""
    embedding_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    embedding_model: str = "text-embedding-v4"
    embedding_dimensions: int = Field(default=1024, ge=1)
    embedding_batch_size: int = Field(default=16, ge=1, le=128)

    chat_api_key: str = ""
    chat_base_url: str = "https://api.deepseek.com/v1"
    chat_model: str = "deepseek-chat"
    chat_temperature: float = Field(default=0.2, ge=0, le=2)
    chat_max_history_messages: int = Field(default=20, ge=0, le=100)
    max_context_chars: int = Field(default=40_000, ge=2_000, le=200_000)

    vision_api_key: str = ""
    vision_base_url: str = ""
    vision_model: str = ""
    vision_max_image_bytes: int = Field(default=15 * 1024 * 1024, ge=1)

    max_upload_mb: int = Field(default=50, ge=1, le=200)
    chunk_size: int = Field(default=1200, ge=200, le=8000)
    chunk_overlap: int = Field(default=180, ge=0)
    retrieval_top_k: int = Field(default=6, ge=1, le=30)
    retrieval_candidates: int = Field(default=24, ge=1, le=200)
    pdf_vision_min_text_chars: int = Field(default=40, ge=0)
    data_dir: Path = Path("./storage")

    @field_validator("chunk_overlap")
    @classmethod
    def validate_overlap(cls, value: int, info):
        chunk_size = info.data.get("chunk_size", 1200)
        if value >= chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
        return value

    @field_validator("retrieval_candidates")
    @classmethod
    def validate_candidates(cls, value: int, info):
        top_k = info.data.get("retrieval_top_k", 6)
        if value < top_k:
            raise ValueError("RETRIEVAL_CANDIDATES must be >= RETRIEVAL_TOP_K")
        return value

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def vision_enabled(self) -> bool:
        return bool(self.vision_api_key and self.vision_base_url and self.vision_model)


@lru_cache
def get_settings() -> Settings:
    return Settings()
