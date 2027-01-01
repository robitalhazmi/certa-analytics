"""FastAPI application factory and lifespan wiring for Certa Analytics."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import RequestResponseEndpoint

from app.api.v1.health import HealthResponse, build_health_response
from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging, get_logger
from app.db.session import DatabaseManager
from app.services.storage import get_storage_adapter

logger = get_logger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        db_manager = DatabaseManager(resolved_settings)
        storage = get_storage_adapter(resolved_settings)
        await storage.ensure_ready()

        app.state.settings = resolved_settings
        app.state.db = db_manager
        app.state.storage = storage

        logger.info(
            "api_started",
            app_name=resolved_settings.app_name,
            version=resolved_settings.app_version,
            environment=resolved_settings.app_env,
            storage_backend=storage.backend_name,
            db_configured=db_manager.engine is not None,
        )
        try:
            yield
        finally:
            await db_manager.dispose()
            logger.info("api_stopped")

    docs_url = None if resolved_settings.app_env == "production" else "/docs"
    redoc_url = None if resolved_settings.app_env == "production" else "/redoc"

    app = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
        docs_url=docs_url,
        redoc_url=redoc_url,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def log_requests(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        started_at = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - started_at) * 1000.0, 2)
        logger.info(
            "http_request",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )
        return response

    app.include_router(api_v1_router, prefix=resolved_settings.api_v1_prefix)

    @app.get(
        "/health",
        response_model=HealthResponse,
        include_in_schema=False,
    )
    async def health_alias(request: Request) -> HealthResponse:
        """Root `/health` alias matching Coolify & Walkthrough health check probes."""
        return await build_health_response(request)

    return app


app = create_app()
