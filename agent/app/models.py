from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(StrictModel):
    role: MessageRole
    content: str = Field(min_length=1, max_length=100_000)


class DocumentMetadata(StrictModel):
    tenant_id: str = Field(min_length=1, max_length=128)
    knowledge_base_id: str = Field(min_length=1, max_length=128)
    document_id: str = Field(min_length=1, max_length=128)
    file_id: str | None = Field(default=None, max_length=128)
    file_name: str = Field(default="", max_length=255)
    source_type: str = Field(default="file", max_length=64)
    tags: list[str] = Field(default_factory=list, max_length=32)

    @field_validator("tenant_id", "knowledge_base_id", "document_id")
    @classmethod
    def strip_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(v.strip()[:64] for v in values if v.strip()))


class RetrievalFilters(StrictModel):
    tenant_id: str = Field(min_length=1, max_length=128)
    knowledge_base_ids: list[str] = Field(default_factory=list)
    document_ids: list[str] = Field(default_factory=list)
    source_types: list[str] = Field(default_factory=list)

    @field_validator("knowledge_base_ids", "document_ids", "source_types")
    @classmethod
    def clean_values(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(v.strip()[:128] for v in values if v.strip()))


class TextIngestRequest(StrictModel):
    metadata: DocumentMetadata
    content: str = Field(min_length=1, max_length=5_000_000)


class DeleteDocumentRequest(StrictModel):
    tenant_id: str = Field(min_length=1, max_length=128)
    document_id: str = Field(min_length=1, max_length=128)


class RetrievedChunk(StrictModel):
    chunk_id: str
    content: str
    score: float
    vector_score: float
    lexical_score: float
    tenant_id: str
    knowledge_base_id: str
    document_id: str
    file_id: str | None = None
    file_name: str = ""
    source_type: str = "file"
    page_number: int | None = None
    chunk_index: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class SearchRequest(StrictModel):
    query: str = Field(min_length=1, max_length=20_000)
    filters: RetrievalFilters
    top_k: int | None = Field(default=None, ge=1, le=30)


class SearchResponse(StrictModel):
    query: str
    hits: list[RetrievedChunk]


class IngestResponse(StrictModel):
    tenant_id: str
    knowledge_base_id: str
    document_id: str
    chunks: int
    sections: int
    extracted_chars: int
    collection: str


class AnalyzeResponse(StrictModel):
    file_name: str
    content_type: str
    extracted_chars: int
    sections: list[dict[str, Any]]


class ChatRequest(StrictModel):
    question: str = Field(min_length=1, max_length=20_000)
    filters: RetrievalFilters
    history: list[ChatMessage] = Field(default_factory=list)
    top_k: int | None = Field(default=None, ge=1, le=30)


class Citation(StrictModel):
    index: int
    chunk_id: str
    document_id: str
    file_name: str
    page_number: int | None = None
    score: float


class ChatResponse(StrictModel):
    answer: str
    citations: list[Citation]
