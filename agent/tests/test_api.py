from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_reports_missing_configuration(monkeypatch) -> None:
    monkeypatch.setenv("DASHVECTOR_API_KEY", "")
    monkeypatch.setenv("DASHVECTOR_ENDPOINT", "")
    monkeypatch.setenv("EMBEDDING_API_KEY", "")
    monkeypatch.setenv("CHAT_API_KEY", "")

    from app.config import get_settings

    get_settings.cache_clear()
    client = TestClient(app)
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "degraded"
