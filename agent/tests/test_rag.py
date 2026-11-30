from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from app.clients.dashvector import VectorHit
from app.config import Settings
from app.models import ChatRequest, RetrievalFilters
from app.services.rag import RAGService


class FakeEmbeddings:
    async def embed(self, texts):
        return [[0.1, 0.2, 0.3] for _ in texts]


class FakeVectorStore:
    def __init__(self, hits: list[VectorHit]) -> None:
        self.hits = hits
        self.filter_expression = ""

    async def query(self, *, vector, top_k, filter_expression):
        self.filter_expression = filter_expression
        return self.hits


class FakeChat:
    async def stream(self, messages) -> AsyncIterator[str]:
        assert "知识库资料" in messages[0]["content"]
        yield "根据资料，"
        yield "交货期为 30 天 [1]。"


async def test_answer_returns_citations_and_scoped_search() -> None:
    store = FakeVectorStore(
        [
            VectorHit(
                id="chunk-1",
                score=0.91,
                fields={
                    "tenant_id": "t1",
                    "knowledge_base_id": "orders",
                    "document_id": "order:1",
                    "file_name": "订单一号",
                    "source_type": "mysql",
                    "content": "交货期为 30 天。",
                    "chunk_index": 0,
                    "page_number": 0,
                    "tags": ["order"],
                },
            )
        ]
    )
    service = RAGService(
        settings=Settings(app_env="test", retrieval_candidates=10, retrieval_top_k=3),
        embeddings=FakeEmbeddings(),
        vector_store=store,
        chat_model=FakeChat(),
    )
    answer, citations = await service.answer(
        ChatRequest(
            question="交货期多久？",
            filters=RetrievalFilters(
                tenant_id="t1",
                knowledge_base_ids=["orders"],
            ),
        )
    )

    assert answer == "根据资料，交货期为 30 天 [1]。"
    assert citations[0].file_name == "订单一号"
    assert store.filter_expression == ('tenant_id = "t1" and knowledge_base_id = "orders"')
