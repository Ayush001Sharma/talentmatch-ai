"""
Pagination helpers for list endpoints.

Usage in a route:

    from app.utils.pagination import PaginationParams, Pagination

    @router.get("/items")
    async def list_items(pagination: Pagination) -> PaginatedResponse[ItemRead]:
        items = await service.list(offset=pagination.offset, limit=pagination.size)
        ...
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Query

from app.config.settings import get_settings

# Resolved once at import time — safe because settings are immutable after startup.
_settings = get_settings()


class PaginationParams:
    """
    FastAPI dependency that extracts and validates page / size query parameters.

    - page  : 1-indexed page number (default 1).
    - size  : number of items per page, capped at MAX_PAGE_SIZE from settings.
    - offset: computed property used directly in repository queries.
    """

    def __init__(
        self,
        page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
        size: int = Query(
            default=_settings.DEFAULT_PAGE_SIZE,
            ge=1,
            le=_settings.MAX_PAGE_SIZE,
            description="Items per page",
        ),
    ) -> None:
        self.page = page
        self.size = size

    @property
    def offset(self) -> int:
        """Zero-based row offset for SQL OFFSET clauses."""
        return (self.page - 1) * self.size


# Convenience type alias — use this in route signatures.
Pagination = Annotated[PaginationParams, Depends(PaginationParams)]
