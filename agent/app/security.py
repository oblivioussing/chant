from __future__ import annotations

import hmac

from fastapi import Header

from .config import get_settings
from .errors import AgentError


async def require_internal_token(
    authorization: str | None = Header(default=None),
    x_internal_token: str | None = Header(default=None),
) -> None:
    expected = get_settings().internal_api_token.strip()
    if not expected:
        if get_settings().app_env in {"development", "test"}:
            return
        raise AgentError("INTERNAL_API_TOKEN is not configured", status_code=503)

    supplied = x_internal_token or ""
    if not supplied and authorization and authorization.startswith("Bearer "):
        supplied = authorization[7:].strip()
    if not supplied or not hmac.compare_digest(supplied, expected):
        raise AgentError("invalid internal token", status_code=401)
