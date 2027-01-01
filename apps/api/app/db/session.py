"""Async SQLAlchemy engine lifecycle and connectivity verification."""

from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Literal

from fastapi import HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True, slots=True)
class DatabaseHealth:
    """Snapshot of async PostgreSQL connectivity."""

    status: Literal["connected", "disconnected", "not_configured"]
    configured: bool
    latency_ms: float | None
    detail: str | None = None


def build_async_engine(settings: Settings) -> AsyncEngine | None:
    """Construct a low-memory async SQLAlchemy engine when DATABASE_URL is set."""
    url = settings.async_database_url
    if not url:
        return None

    connect_args: dict[str, object] = {}
    if settings.database_requires_ssl:
        connect_args["ssl"] = "require"

    return create_async_engine(
        url,
        pool_pre_ping=True,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_recycle=300,
        connect_args=connect_args,
    )


class DatabaseManager:
    """Manages async SQLAlchemy engine and session lifecycle for the FastAPI app."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self.engine: AsyncEngine | None = build_async_engine(settings)
        self.session_factory: async_sessionmaker[AsyncSession] | None = (
            async_sessionmaker(self.engine, expire_on_commit=False)
            if self.engine is not None
            else None
        )

    async def check_health(self, timeout_sec: float | None = None) -> DatabaseHealth:
        """Execute a lightweight `SELECT 1` probe with bounded timeout."""
        if self.engine is None:
            return DatabaseHealth(
                status="not_configured",
                configured=False,
                latency_ms=None,
                detail="DATABASE_URL is not configured",
            )

        effective_timeout = timeout_sec or self._settings.db_health_timeout_sec
        started_at = time.perf_counter()
        try:
            await asyncio.wait_for(self._ping(), timeout=effective_timeout)
        except TimeoutError:
            elapsed_ms = round((time.perf_counter() - started_at) * 1000.0, 2)
            logger.warning("db_health_timeout", timeout_sec=effective_timeout)
            return DatabaseHealth(
                status="disconnected",
                configured=True,
                latency_ms=elapsed_ms,
                detail="Connection timed out",
            )
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - started_at) * 1000.0, 2)
            logger.warning("db_health_failed", error_type=type(exc).__name__, error=str(exc))
            return DatabaseHealth(
                status="disconnected",
                configured=True,
                latency_ms=elapsed_ms,
                detail=type(exc).__name__,
            )

        elapsed_ms = round((time.perf_counter() - started_at) * 1000.0, 2)
        return DatabaseHealth(
            status="connected",
            configured=True,
            latency_ms=elapsed_ms,
            detail=None,
        )

    async def _ping(self) -> None:
        if self.engine is None:
            return
        async with self.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

    async def dispose(self) -> None:
        """Gracefully close all pooled database connections."""
        if self.engine is not None:
            await self.engine.dispose()


async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding an async database session."""
    db_manager: DatabaseManager = request.app.state.db
    if db_manager.session_factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured",
        )
    async with db_manager.session_factory() as session:
        yield session
