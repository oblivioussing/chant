from __future__ import annotations

from functools import lru_cache

from .clients.dashvector import DashVectorStore
from .clients.embeddings import EmbeddingClient
from .clients.llm import ChatModel
from .clients.vision import VisionClient
from .config import get_settings
from .services.extractor import DocumentExtractor
from .services.rag import RAGService


@lru_cache
def get_rag_service() -> RAGService:
    settings = get_settings()
    return RAGService(
        settings=settings,
        embeddings=EmbeddingClient(settings),
        vector_store=DashVectorStore(settings),
        chat_model=ChatModel(settings),
    )


@lru_cache
def get_extractor() -> DocumentExtractor:
    settings = get_settings()
    return DocumentExtractor(settings, VisionClient(settings))


def reset_runtime() -> None:
    """Clear cached clients; used by tests after changing settings."""
    get_settings.cache_clear()
    get_rag_service.cache_clear()
    get_extractor.cache_clear()
