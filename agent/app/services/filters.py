from __future__ import annotations

import json

from ..models import RetrievalFilters


def build_dashvector_filter(filters: RetrievalFilters) -> str:
    parts = [f"tenant_id = {_quote(filters.tenant_id)}"]
    _append_in(parts, "knowledge_base_id", filters.knowledge_base_ids)
    _append_in(parts, "document_id", filters.document_ids)
    _append_in(parts, "source_type", filters.source_types)
    return " and ".join(parts)


def _append_in(parts: list[str], field: str, values: list[str]) -> None:
    if not values:
        return
    if len(values) == 1:
        parts.append(f"{field} = {_quote(values[0])}")
        return
    expression = " or ".join(f"{field} = {_quote(value)}" for value in values)
    parts.append(f"({expression})")


def _quote(value: str) -> str:
    # JSON string escaping matches DashVector's SQL-like string literal syntax.
    return json.dumps(value, ensure_ascii=False)
