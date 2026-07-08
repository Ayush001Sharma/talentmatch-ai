"""
Global exception handlers for FastAPI.

All application-level exceptions are caught here and converted into
uniform JSON error responses. Internal error details are never leaked
to clients — only safe, human-readable messages are returned.

Response envelope (all errors):
    {
        "error":      "<ExceptionClassName>",
        "message":    "<safe human-readable description>",
        "request_id": "<UUID from X-Request-ID header>"
    }

Register all handlers by calling register_exception_handlers(app) once
in app/main.py immediately after the FastAPI instance is created.
"""

from __future__ import annotations

import structlog
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.exceptions import (
    AIServiceError,
    BusinessRuleViolationError,
    ConflictError,
    FileStorageError,
    NotFoundError,
    ParseError,
    TalentMatchException,
)

logger = structlog.get_logger(__name__)


def _request_id(request: Request) -> str:
    """Extract the request ID injected by RequestIDMiddleware."""
    return request.headers.get("X-Request-ID", "unknown")


def _error_body(error: str, message: str, request: Request) -> dict[str, str]:
    return {"error": error, "message": message, "request_id": _request_id(request)}


def register_exception_handlers(app: FastAPI) -> None:
    """Attach all exception handlers to the FastAPI application."""

    # ── 404 Not Found ─────────────────────────────────────────────────────
    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
        logger.warning("error.not_found", message=exc.message)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=_error_body("NotFoundError", exc.message, request),
        )

    # ── 409 Conflict ──────────────────────────────────────────────────────
    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
        logger.warning("error.conflict", message=exc.message)
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=_error_body("ConflictError", exc.message, request),
        )

    # ── 422 Business Rule Violation ───────────────────────────────────────
    @app.exception_handler(BusinessRuleViolationError)
    async def business_rule_handler(
        request: Request, exc: BusinessRuleViolationError
    ) -> JSONResponse:
        logger.warning("error.business_rule", message=exc.message)
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_body("BusinessRuleViolationError", exc.message, request),
        )

    # ── 422 Resume Parse Error ────────────────────────────────────────────
    @app.exception_handler(ParseError)
    async def parse_error_handler(request: Request, exc: ParseError) -> JSONResponse:
        logger.warning("error.parse", message=exc.message)
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_body("ParseError", exc.message, request),
        )

    # ── 500 File Storage Error ────────────────────────────────────────────
    @app.exception_handler(FileStorageError)
    async def file_storage_handler(
        request: Request, exc: FileStorageError
    ) -> JSONResponse:
        logger.error("error.file_storage", message=exc.message)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_body("FileStorageError", exc.message, request),
        )

    # ── 503 AI Service Error ──────────────────────────────────────────────
    @app.exception_handler(AIServiceError)
    async def ai_service_handler(
        request: Request, exc: AIServiceError
    ) -> JSONResponse:
        logger.error("error.ai_service", message=exc.message)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=_error_body("AIServiceError", exc.message, request),
        )

    # ── 422 Pydantic Request Validation ───────────────────────────────────
    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # Flatten Pydantic's nested error structure into a list of field paths.
        field_errors = [
            {"field": " → ".join(str(loc) for loc in err["loc"]), "message": err["msg"]}
            for err in exc.errors()
        ]
        logger.warning("error.request_validation", errors=field_errors)
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "RequestValidationError",
                "message": "Request validation failed.",
                "fields": field_errors,
                "request_id": _request_id(request),
            },
        )

    # ── 500 Catch-all ─────────────────────────────────────────────────────
    # Must be registered last so specific handlers above take priority.
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        # Log the full traceback server-side; never surface it to the client.
        logger.exception("error.unhandled", exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_body(
                "InternalServerError", "An unexpected error occurred.", request
            ),
        )

    # Suppress FastAPI's default handler for TalentMatchException subtypes
    # that are not individually handled above (future-proofing).
    @app.exception_handler(TalentMatchException)
    async def base_exception_handler(
        request: Request, exc: TalentMatchException
    ) -> JSONResponse:
        logger.error("error.unhandled_domain", message=exc.message, exc_type=type(exc).__name__)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_body(type(exc).__name__, exc.message, request),
        )
