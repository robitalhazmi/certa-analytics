"""Integration tests for `/api/v1/health` and `/health`."""

from __future__ import annotations

from pathlib import Path

from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.db.session import DatabaseHealth
from app.main import create_app


async def test_health_endpoint_without_database_configured(async_client: AsyncClient) -> None:
    response = await async_client.get("/api/v1/health")
    assert response.status_code == 200

    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["app"] == "Certa Analytics API"
    assert payload["version"] == "0.1.0"
    assert payload["environment"] == "test"
    assert payload["storage_backend"] == "local"
    assert payload["database"]["status"] == "not_configured"
    assert payload["database"]["configured"] is False
    assert payload["memory"]["rss_mb"] > 0
    assert payload["memory"]["limit_mb"] == 512
    assert 0 <= payload["memory"]["utilization_pct"] < 100


async def test_health_endpoint_when_database_connected(tmp_path: Path) -> None:
    settings = Settings(
        app_env="test",
        database_url="",
        storage_path=tmp_path / "storage",
        memory_limit_mb=512,
    )
    app = create_app(settings)

    async with app.router.lifespan_context(app):

        async def _fake_healthy_check(timeout_sec: float | None = None) -> DatabaseHealth:
            del timeout_sec
            return DatabaseHealth(status="connected", configured=True, latency_ms=4.2, detail=None)

        app.state.db.check_health = _fake_healthy_check

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            response = await client.get("/api/v1/health")
            assert response.status_code == 200
            payload = response.json()
            assert payload["status"] == "ok"
            assert payload["database"]["status"] == "connected"
            assert payload["database"]["latency_ms"] == 4.2


async def test_root_health_alias_returns_same_contract(async_client: AsyncClient) -> None:
    response = await async_client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["app"] == "Certa Analytics API"
    assert "memory" in payload
    assert "database" in payload
