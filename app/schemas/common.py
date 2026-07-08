"""
Shared schema components reused across all domain schemas.

Centralising common types here prevents duplication and ensures
consistent API response shapes throughout the codebase.
"""

from __future__ import annotations

import math
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Base configs
# ---------------------------------------------------------------------------

# Applied to all response models that are populated from SQLAlchemy ORM
# objects.  from_attributes=True enables model.model_validate(orm_instance).
ORM_READ_CONFIG = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Generic pagination
# ---------------------------------------------------------------------------

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Generic paginated list response.

    Usage:
        PaginatedResponse[JobRead](items=[...], total=42, page=1, size=20)

    The `pages` field is derived — callers must not pass it explicitly.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    items: list[T] = Field(description="Items on the current page")
    total: int = Field(ge=0, description="Total number of matching records")
    page: int = Field(ge=1, description="Current page number (1-indexed)")
    size: int = Field(ge=1, description="Number of items per page")
    pages: int = Field(ge=0, description="Total number of pages")

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        page: int,
        size: int,
    ) -> "PaginatedResponse[T]":
        """Factory that computes `pages` automatically."""
        pages = math.ceil(total / size) if size > 0 else 0
        return cls(items=items, total=total, page=page, size=size, pages=pages)


# ---------------------------------------------------------------------------
# Error response (matches global exception handler envelope)
# ---------------------------------------------------------------------------


class FieldError(BaseModel):
    """Individual field-level validation error."""

    field: str = Field(description="Dot-separated field path")
    message: str = Field(description="Human-readable error description")


class ErrorResponse(BaseModel):
    """
    Uniform error envelope returned by all exception handlers.

    Matches the shape produced by app.api.middleware.error_handler
    so clients can rely on a single parsing strategy.
    """

    error: str = Field(description="Exception class name")
    message: str = Field(description="Human-readable error message")
    request_id: str = Field(description="Correlation ID from X-Request-ID header")
    fields: list[FieldError] | None = Field(
        default=None,
        description="Per-field validation errors (RequestValidationError only)",
    )


# ---------------------------------------------------------------------------
# Shared simple types
# ---------------------------------------------------------------------------


class HealthResponse(BaseModel):
    """System health check response."""

    status: str
    app: str | None = None
    database: str | None = None


class MessageResponse(BaseModel):
    """Generic success message for operations that return no body."""

    message: str = Field(description="Human-readable confirmation")
