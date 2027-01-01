"""Unit tests for Pydantic Settings loading and Neon URL normalization."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.core.config import Settings


def test_default_settings_memory_and_storage(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, storage_path=tmp_path / "files")
    assert settings.memory_limit_mb == 512
    assert settings.storage_backend == "local"
    assert settings.cors_origins_list == ["http://localhost:3000"]


def test_neon_database_url_normalization() -> None:
    settings = Settings(
        _env_file=None,
        database_url=(
            "postgresql://user:secret@ep-cool-leaf.ap-southeast-1.aws.neon.tech/neondb"
            "?sslmode=require&channel_binding=require"
        ),
    )
    assert settings.async_database_url == (
        "postgresql+asyncpg://user:secret@ep-cool-leaf.ap-southeast-1.aws.neon.tech/neondb"
    )
    assert settings.database_requires_ssl is True


def test_postgres_scheme_alias_and_ssl_disable() -> None:
    settings = Settings(
        _env_file=None,
        database_url="postgres://certa:pass@localhost:5432/certa_analytics?sslmode=disable",
    )
    assert settings.async_database_url == (
        "postgresql+asyncpg://certa:pass@localhost:5432/certa_analytics"
    )
    assert settings.database_requires_ssl is False


def test_cors_origins_parsing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", " http://localhost:3000 , https://app.certa.id ")
    settings = Settings(_env_file=None)
    assert settings.cors_origins_list == ["http://localhost:3000", "https://app.certa.id"]
