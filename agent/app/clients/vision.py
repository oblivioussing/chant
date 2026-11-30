from __future__ import annotations

import base64

from openai import AsyncOpenAI

from ..config import Settings
from ..errors import AgentError


class VisionClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        if settings.vision_enabled:
            self._client = AsyncOpenAI(
                api_key=settings.vision_api_key,
                base_url=settings.vision_base_url,
            )
        else:
            self._client = None

    @property
    def enabled(self) -> bool:
        return self._client is not None

    async def analyze_image(self, data: bytes, mime_type: str, file_name: str) -> str:
        if self._client is None:
            raise AgentError(
                "vision model is not configured: set VISION_API_KEY, VISION_BASE_URL "
                "and VISION_MODEL",
                status_code=503,
            )
        if len(data) > self.settings.vision_max_image_bytes:
            raise AgentError("image is too large for the vision model", status_code=413)
        encoded = base64.b64encode(data).decode("ascii")
        response = await self._client.chat.completions.create(
            model=self.settings.vision_model,
            temperature=0,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "请完整提取这张业务资料图片中的文字、表格、字段名和数值。"
                                "保留行列关系、层级和单位；无法辨认的内容标记为“无法辨认”，"
                                "不要猜测。只输出可核实内容。"
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{encoded}",
                                "detail": "high",
                            },
                        },
                        {
                            "type": "text",
                            "text": f"文件名：{file_name}",
                        },
                    ],
                }
            ],
        )
        if not response.choices:
            raise AgentError("vision model returned no choices", status_code=502)
        content = response.choices[0].message.content or ""
        if not content.strip():
            raise AgentError("vision model returned empty content", status_code=502)
        return content.strip()
