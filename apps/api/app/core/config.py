"""Application settings loaded from environment variables and `.env`."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_LIBPQ_UNSUPPORTED_PARAMS = frozenset({"sslmode", "channel_binding"})
_SSL_REQUIRED_MODES = frozenset({"require", "verify-ca", "verify-full", "prefer"})


class Settings(BaseSettings):
    """Typed application settings for Certa Analytics API."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Certa Analytics API"
    app_version: str = "0.1.0"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["json", "console"] = "json"
    api_v1_prefix: str = "/api/v1"

    database_url: str = ""
    db_pool_size: int = Field(default=3, ge=1, le=10)
    db_max_overflow: int = Field(default=2, ge=0, le=10)
    db_health_timeout_sec: float = Field(default=2.0, gt=0.1, le=10.0)

    cors_origins: str = "http://localhost:3000"

    storage_backend: Literal["local", "supabase"] = "local"
    storage_path: Path = Path("./data/files")

    memory_limit_mb: int = Field(default=512, ge=64, le=4096)
    jwt_secret: str = "change-me-in-production"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def database_requires_ssl(self) -> bool:
        """Detect whether asyncpg should enable TLS (e.g., Neon PostgreSQL)."""
        raw = self.database_url.strip()
        if not raw:
            return False
        parsed = urlsplit(raw)
        params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        sslmode = params.get("sslmode", "").lower()
        if sslmode in _SSL_REQUIRED_MODES:
            return True
        if sslmode == "disable":
            return False
        hostname = (parsed.hostname or "").lower()
        return hostname.endswith(".neon.tech")

    @property
    def async_database_url(self) -> str:
        """Normalize Postgres URLs for SQLAlchemy asyncpg compatibility.

        Neon connection strings commonly use `postgresql://` with `sslmode=require`
        and `channel_binding=require`, which libpq supports but asyncpg rejects as
        query parameters. SSL is passed via `connect_args` in the DB session module.
        """
        raw = self.database_url.strip()
        if not raw:
            return ""

        if raw.startswith("postgres://"):
            raw = "postgresql+asyncpg://" + raw.removeprefix("postgres://")
        elif raw.startswith("postgresql://"):
            raw = "postgresql+asyncpg://" + raw.removeprefix("postgresql://")

        parsed = urlsplit(raw)
        filtered_params = [
            (key, value)
            for key, value in parse_qsl(parsed.query, keep_blank_values=True)
            if key.lower() not in _LIBPQ_UNSUPPORTED_PARAMS
        ]
        clean_query = urlencode(filtered_params)
        return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, clean_query, parsed.fragment))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
