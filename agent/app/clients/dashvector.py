from __future__ import annotations

import asyncio
import hashlib
import logging
from dataclasses import dataclass, field
from typing import Any

from ..config import Settings
from ..errors import AgentError

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class VectorHit:
    id: str
    score: float
    fields: dict[str, Any] = field(default_factory=dict)


class DashVectorStore:
    """Small async facade over the synchronous DashVector Python SDK."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = None
        self._collection = None
        self._lock = asyncio.Lock()

    def _get_client_sync(self):
        if self._client is not None:
            return self._client
        if not self.settings.dashvector_api_key or not self.settings.dashvector_endpoint:
            raise AgentError(
                "DashVector is not configured: set DASHVECTOR_API_KEY and DASHVECTOR_ENDPOINT",
                status_code=503,
            )
        import dashvector

        self._client = dashvector.Client(
            api_key=self.settings.dashvector_api_key,
            endpoint=self.settings.dashvector_endpoint,
        )
        return self._client

    def _get_collection_sync(self):
        if self._collection is not None:
            return self._collection
        client = self._get_client_sync()
        name = self.settings.dashvector_collection
        try:
            collection = client.get(name=name)
        except Exception:
            collection = None

        if not collection:
            result = client.create(
                name=name,
                dimension=self.settings.dashvector_dimensions,
            )
            if not result:
                raise AgentError(
                    f"failed to create DashVector collection {name}: {result}",
                    status_code=502,
                )
            collection = client.get(name=name)
        if not collection:
            raise AgentError(f"DashVector collection {name} is unavailable", status_code=502)
        self._collection = collection
        return collection

    async def ensure_collection(self) -> None:
        async with self._lock:
            await asyncio.to_thread(self._get_collection_sync)

    async def upsert(
        self,
        *,
        ids: list[str],
        vectors: list[list[float]],
        fields: list[dict[str, Any]],
    ) -> None:
        if not ids:
            return
        if not (len(ids) == len(vectors) == len(fields)):
            raise ValueError("ids, vectors and fields must have the same length")

        def run() -> None:
            from dashvector import Doc

            collection = self._get_collection_sync()
            docs = [
                Doc(id=doc_id, vector=vector, fields=values)
                for doc_id, vector, values in zip(ids, vectors, fields, strict=True)
            ]
            result = collection.upsert(docs)
            if not result:
                raise AgentError(f"DashVector upsert failed: {result}", status_code=502)

        await asyncio.to_thread(run)

    async def query(
        self,
        *,
        vector: list[float],
        top_k: int,
        filter_expression: str,
    ) -> list[VectorHit]:
        def run() -> list[VectorHit]:
            collection = self._get_collection_sync()
            result = collection.query(
                vector=vector,
                topk=top_k,
                filter=filter_expression,
                output_fields=[
                    "tenant_id",
                    "knowledge_base_id",
                    "document_id",
                    "file_id",
                    "file_name",
                    "source_type",
                    "content",
                    "chunk_index",
                    "page_number",
                    "tags",
                ],
                include_vector=False,
            )
            if not result:
                raise AgentError(f"DashVector query failed: {result}", status_code=502)
            hits: list[VectorHit] = []
            for doc in result.output:
                hits.append(
                    VectorHit(
                        id=str(doc.id),
                        score=float(getattr(doc, "score", 0.0) or 0.0),
                        fields=dict(doc.fields or {}),
                    )
                )
            return hits

        return await asyncio.to_thread(run)

    async def delete_document(self, *, tenant_id: str, document_id: str) -> int:
        escaped_tenant = _quote(tenant_id)
        escaped_document = _quote(document_id)
        filter_expression = f"tenant_id = {escaped_tenant} and document_id = {escaped_document}"

        def run() -> int:
            collection = self._get_collection_sync()
            result = collection.query(
                topk=10_000,
                filter=filter_expression,
                output_fields=["document_id"],
                include_vector=False,
            )
            if not result:
                raise AgentError(f"DashVector delete lookup failed: {result}", status_code=502)
            ids = [str(doc.id) for doc in result.output]
            if not ids:
                return 0
            deleted = collection.delete(ids=ids)
            if not deleted:
                raise AgentError(f"DashVector delete failed: {deleted}", status_code=502)
            return len(ids)

        return await asyncio.to_thread(run)

    async def stats(self) -> dict[str, Any]:
        def run() -> dict[str, Any]:
            result = self._get_collection_sync().stats()
            if not result:
                raise AgentError(f"DashVector stats failed: {result}", status_code=502)
            output = getattr(result, "output", result)
            if hasattr(output, "model_dump"):
                return output.model_dump()
            if isinstance(output, dict):
                return output
            return {"value": str(output)}

        return await asyncio.to_thread(run)


def chunk_id(
    *,
    tenant_id: str,
    knowledge_base_id: str,
    document_id: str,
    chunk_index: int,
) -> str:
    raw = f"{tenant_id}\0{knowledge_base_id}\0{document_id}\0{chunk_index}".encode()
    return hashlib.sha256(raw).hexdigest()


def _quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'
