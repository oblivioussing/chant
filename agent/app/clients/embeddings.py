from __future__ import annotations

from collections.abc import Sequence

from openai import AsyncOpenAI

from ..config import Settings
from ..errors import AgentError


class EmbeddingClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if not settings.embedding_api_key:
            self._client = None
        else:
            self._client = AsyncOpenAI(
                api_key=settings.embedding_api_key,
                base_url=settings.embedding_base_url,
            )

    async def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        if self._client is None:
            raise AgentError("EMBEDDING_API_KEY is not configured", status_code=503)
        result: list[list[float]] = []
        batch_size = self.settings.embedding_batch_size
        for offset in range(0, len(texts), batch_size):
            batch = list(texts[offset : offset + batch_size])
            kwargs = {
                "model": self.settings.embedding_model,
                "input": batch,
            }
            if self.settings.embedding_dimensions:
                kwargs["dimensions"] = self.settings.embedding_dimensions
            response = await self._client.embeddings.create(**kwargs)
            ordered = sorted(response.data, key=lambda item: item.index)
            result.extend([list(item.embedding) for item in ordered])

        expected = self.settings.dashvector_dimensions
        for index, vector in enumerate(result):
            if len(vector) != expected:
                raise AgentError(
                    "embedding dimension mismatch: "
                    f"item {index} has {len(vector)}, DashVector expects {expected}",
                    status_code=500,
                )
        return result
