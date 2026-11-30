from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI

from ..config import Settings
from ..errors import AgentError


class ChatModel:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if not settings.chat_api_key:
            self._client = None
        else:
            self._client = AsyncOpenAI(
                api_key=settings.chat_api_key,
                base_url=settings.chat_base_url,
            )

    async def stream(self, messages: list[dict[str, Any]]) -> AsyncIterator[str]:
        if self._client is None:
            raise AgentError("CHAT_API_KEY is not configured", status_code=503)
        stream = await self._client.chat.completions.create(
            model=self.settings.chat_model,
            messages=messages,
            temperature=self.settings.chat_temperature,
            stream=True,
        )
        async for chunk in stream:
            if not chunk.choices:
                continue
            content = chunk.choices[0].delta.content
            if content:
                yield content

    async def complete(self, messages: list[dict[str, Any]]) -> str:
        if self._client is None:
            raise AgentError("CHAT_API_KEY is not configured", status_code=503)
        response = await self._client.chat.completions.create(
            model=self.settings.chat_model,
            messages=messages,
            temperature=self.settings.chat_temperature,
        )
        if not response.choices:
            raise AgentError("chat model returned no choices", status_code=502)
        return response.choices[0].message.content or ""
