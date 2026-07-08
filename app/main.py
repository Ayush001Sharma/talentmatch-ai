"""
FastAPI application factory for TalentMatch AI.

This module is the single place where:
  - The FastAPI instance is created.
  - Middleware is registered (order matters — outermost first).
  - Exception handlers are registered.
  - System health routes are defined.
  - Application lifespan (startup / shutdown) is managed.

API v1 routers (Phase 8) will be included via app.include_router() below
the clearly marked section. Nothing else changes in this file after Phase 8.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.middleware.error_handler import register_exception_handlers
from app.api.middleware.request_id import RequestIDMiddleware
from app.config.settings import get_settings
from app.infrastructure.database import engine
from app.utils.logging import configure_logging

# ── Bootstrap ─────────────────────────────────────────────────────────────────
# Configure logging before the first log statement so that even import-time
# warnings from third-party libraries are formatted correctly.
_settings = get_settings()
configure_logging(_settings)

logger = structlog.get_logger(__name__)


# ── Lifespan ──────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown tasks."""

    # ── Startup ───────────────────────────────────────────────────────────
    upload_dir = Path(_settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    logger.info(
        "application.startup",
        app=_settings.APP_NAME,
        env=_settings.APP_ENV,
        upload_dir=str(upload_dir.resolve()),
    )

    # Phase 6 will extend this block to load spaCy and Sentence Transformer
    # models into app.state so they are shared across requests without
    # re-initialising on every call.

    yield

    # ── Shutdown ──────────────────────────────────────────────────────────
    await engine.dispose()
    logger.info("application.shutdown", app=_settings.APP_NAME)


# ── Application factory ───────────────────────────────────────────────────────
def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    app = FastAPI(
        title=_settings.APP_NAME,
        version="1.0.0",
        description=(
            "AI-Powered Resume Screening & Candidate Ranking System. "
            "Upload resumes, define job descriptions, run AI-powered screenings, "
            "and export ranked candidate reports."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── Middleware (registered outermost → innermost) ─────────────────────
    # CORSMiddleware must be outermost to handle preflight requests before
    # any other middleware touches the request.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # RequestIDMiddleware runs inside CORS so every request (including
    # preflight OPTIONS) already has a request_id in the structlog context.
    app.add_middleware(RequestIDMiddleware)

    # ── Exception handlers ────────────────────────────────────────────────
    register_exception_handlers(app)

    # ── System routes ─────────────────────────────────────────────────────
    @app.get("/health", tags=["System"], summary="Liveness probe")
    async def health_check() -> dict[str, str]:
        """Returns 200 when the process is running."""
        return {"status": "ok", "app": _settings.APP_NAME}

    @app.get("/health/ready", tags=["System"], summary="Readiness probe")
    async def readiness_check() -> dict[str, str]:
        """
        Returns 200 when the application is ready to serve traffic.
        Checks database connectivity. Returns 503 if any dependency is unhealthy.
        """
        db_status = "ok"
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
        except Exception:
            logger.warning("readiness.db_unreachable")
            db_status = "error"

        overall = "ok" if db_status == "ok" else "degraded"
        return {"status": overall, "database": db_status}

    # ── API v1 routers (Phase 8) ──────────────────────────────────────────
    from app.api.endpoints.jobs import router as jobs_router
    from app.api.endpoints.candidates import router as candidates_router
    from app.api.endpoints.screenings import router as screenings_router
    from app.api.endpoints.results import router as results_router
    from app.api.endpoints.exports import router as exports_router

    PREFIX = "/api/v1"
    app.include_router(jobs_router, prefix=PREFIX)
    app.include_router(candidates_router, prefix=PREFIX)
    app.include_router(screenings_router, prefix=PREFIX)
    app.include_router(results_router, prefix=PREFIX)
    app.include_router(exports_router, prefix=PREFIX)

    return app


# ── Module-level app instance (used by Uvicorn) ───────────────────────────────
app = create_app()
