"""Shared pytest fixtures for Certa Analytics API tests."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    """Isolated settings fixture with temporary local storage and no external DB."""
    return Settings(
        app_env="test",
        log_level="WARNING",
        database_url="",
        cors_origins="http://localhost:3000,https://certa.example.com",
        storage_backend="local",
        storage_path=tmp_path / "storage",
        memory_limit_mb=512,
    )


@pytest.fixture
async def async_client(test_settings: Settings) -> AsyncIterator[AsyncClient]:
    """Async HTTP client executing FastAPI lifespan cleanly."""
    app = create_app(test_settings)
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            yield client
