from __future__ import annotations

from app.models import RetrievalFilters
from app.services.filters import build_dashvector_filter


def test_build_filter_scopes_tenant_and_lists() -> None:
    expression = build_dashvector_filter(
        RetrievalFilters(
            tenant_id="tenant-a",
            knowledge_base_ids=["orders", "contracts"],
            document_ids=["order:1"],
            source_types=["mysql"],
        )
    )
    assert expression == (
        'tenant_id = "tenant-a" and '
        '(knowledge_base_id = "orders" or knowledge_base_id = "contracts") and '
        'document_id = "order:1" and source_type = "mysql"'
    )


def test_build_filter_escapes_quotes() -> None:
    expression = build_dashvector_filter(RetrievalFilters(tenant_id='tenant"a\\b'))
    assert expression == 'tenant_id = "tenant\\"a\\\\b"'
