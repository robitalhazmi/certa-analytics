"""Health check endpoint exposing app status, DB connectivity, and memory usage."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, Request
from pydantic import BaseModel

from app.core.config import Settings
from app.core.metrics import get_process_memory_mb
from app.db.session import DatabaseManager
from app.services.storage import StorageAdapter

router = APIRouter(tags=["health"])


class DatabaseHealthResponse(BaseModel):
    """Database connectivity status block."""

    status: Literal["connected", "disconnected", "not_configured"]
    configured: bool
    latency_ms: float | None = None
    detail: str | None = None


class MemoryUsageResponse(BaseModel):
    """Process memory metrics compared against the container memory cap."""

    rss_mb: float
    limit_mb: int
    utilization_pct: float


class HealthResponse(BaseModel):
    """Canonical health check response payload."""

    status: Literal["ok", "degraded"]
    app: str
    version: str
    environment: str
    timestamp: datetime
    database: DatabaseHealthResponse
    memory: MemoryUsageResponse
    storage_backend: str


async def build_health_response(request: Request) -> HealthResponse:
    """Assemble live health telemetry from app state."""
    settings: Settings = request.app.state.settings
    db_manager: DatabaseManager = request.app.state.db
    storage: StorageAdapter = request.app.state.storage

    db_health = await db_manager.check_health()
    rss_mb = get_process_memory_mb()
    utilization_pct = round((rss_mb / settings.memory_limit_mb) * 100.0, 2)

    overall_status: Literal["ok", "degraded"] = (
        "ok" if db_health.status == "connected" else "degraded"
    )

    return HealthResponse(
        status=overall_status,
        app=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        timestamp=datetime.now(UTC),
        database=DatabaseHealthResponse(
            status=db_health.status,
            configured=db_health.configured,
            latency_ms=db_health.latency_ms,
            detail=db_health.detail,
        ),
        memory=MemoryUsageResponse(
            rss_mb=rss_mb,
            limit_mb=settings.memory_limit_mb,
            utilization_pct=utilization_pct,
        ),
        storage_backend=storage.backend_name,
    )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check API, database connectivity, and memory usage",
)
async def get_health(request: Request) -> HealthResponse:
    """Return service status, Neon/PostgreSQL connectivity, and process RSS memory."""
    return await build_health_response(request)
