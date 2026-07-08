"""
Screening request and response schemas.

A Screening is immutable after creation — each run always produces a new
record.  Consequently there is no ScreeningUpdate schema.

ORM mapping (ScreeningRead):
    Screening.id               → id
    Screening.job_id           → job_id
    Screening.name             → name
    Screening.status           → status           (Literal)
    Screening.total_candidates → total_candidates
    Screening.processed_count  → processed_count
    Screening.error_count      → error_count
    Screening.started_at       → started_at
    Screening.completed_at     → completed_at
    Screening.created_at       → created_at
    Screening.updated_at       → updated_at
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.config.settings import get_settings
from app.schemas.common import ORM_READ_CONFIG

ScreeningStatus = Literal["pending", "processing", "completed", "failed"]

# Resolved once at import time (safe — settings are immutable after startup).
_settings = get_settings()


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class ScreeningCreate(BaseModel):
    """
    Payload for POST /screenings.

    Creating a screening also triggers its execution — there is no separate
    "run" endpoint.  The service layer transitions status from pending →
    processing → completed (or failed) within the same request.
    """

    job_id: uuid.UUID = Field(description="ID of the job to screen candidates against")
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Human-readable label for this screening batch",
        examples=["Q3 2026 Backend Engineers"],
    )
    candidate_ids: list[uuid.UUID] = Field(
        ...,
        min_length=1,
        description=(
            f"List of candidate IDs to include in this screening "
            f"(max {_settings.MAX_BULK_UPLOAD})"
        ),
    )

    @field_validator("candidate_ids")
    @classmethod
    def _validate_candidate_ids(cls, v: list[uuid.UUID]) -> list[uuid.UUID]:
        """Enforce batch size limit and reject duplicate IDs."""
        if len(v) > _settings.MAX_BULK_UPLOAD:
            raise ValueError(
                f"Maximum {_settings.MAX_BULK_UPLOAD} candidates per screening batch. "
                f"Received {len(v)}."
            )
        if len(v) != len(set(v)):
            raise ValueError("candidate_ids must not contain duplicates.")
        return v

    @field_validator("name", mode="before")
    @classmethod
    def _strip_name(cls, v: str) -> str:
        return v.strip()


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class ScreeningRead(BaseModel):
    """
    Full screening record returned by create and list endpoints.

    The `candidates` and `results` relationships are not embedded here —
    results are fetched via the dedicated /results sub-resource.
    """

    model_config = ORM_READ_CONFIG

    id: uuid.UUID
    job_id: uuid.UUID
    name: str
    status: ScreeningStatus
    total_candidates: int = Field(ge=0)
    processed_count: int = Field(ge=0)
    error_count: int = Field(ge=0)
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime

from app.schemas.common import PaginatedResponse
ScreeningList = PaginatedResponse[ScreeningRead]
