"""
Job request and response schemas.

ORM mapping:
    Job.id                   → JobRead.id                (uuid.UUID)
    Job.title                → JobRead.title             (str)
    Job.description          → JobRead.description       (str)
    Job.required_skills      → JobRead.required_skills   (list[str])
    Job.min_experience_years → JobRead.min_experience_years (float)
    Job.status               → JobRead.status            (Literal)
    Job.embedding            → excluded (internal AI field)
    Job.created_at           → JobRead.created_at        (datetime)
    Job.updated_at           → JobRead.updated_at        (datetime)
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import ORM_READ_CONFIG

# Status values must match what the Screening model accepts.
JobStatus = Literal["draft", "active", "closed"]


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class JobCreate(BaseModel):
    """Payload for POST /jobs."""

    title: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Job title",
        examples=["Senior Backend Engineer"],
    )
    description: str = Field(
        ...,
        min_length=10,
        description="Full job description text",
    )
    required_skills: list[str] = Field(
        default_factory=list,
        description="List of required skill names",
        examples=[["python", "fastapi", "postgresql"]],
    )
    min_experience_years: float = Field(
        default=0.0,
        ge=0.0,
        le=99.9,
        description="Minimum years of experience required",
    )
    status: JobStatus = Field(
        default="active",
        description="Initial status of the job posting",
    )

    @field_validator("required_skills", mode="before")
    @classmethod
    def _normalise_skills(cls, v: list[str]) -> list[str]:
        """Strip whitespace, lowercase, and deduplicate skill names."""
        seen: set[str] = set()
        result: list[str] = []
        for skill in v:
            normalised = skill.strip().lower()
            if normalised and normalised not in seen:
                seen.add(normalised)
                result.append(normalised)
        return result

    @field_validator("title", "description", mode="before")
    @classmethod
    def _strip_whitespace(cls, v: str) -> str:
        return v.strip()


class JobUpdate(BaseModel):
    """
    Payload for PUT /jobs/{job_id}.

    All fields are optional — only supplied fields are updated.
    The service layer must handle partial persistence.
    """

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Updated job title",
    )
    description: str | None = Field(
        default=None,
        min_length=10,
        description="Updated job description",
    )
    required_skills: list[str] | None = Field(
        default=None,
        description="Replacement required skills list (full replacement, not append)",
    )
    min_experience_years: float | None = Field(
        default=None,
        ge=0.0,
        le=99.9,
        description="Updated minimum experience requirement",
    )
    status: JobStatus | None = Field(
        default=None,
        description="Updated job status",
    )

    @field_validator("required_skills", mode="before")
    @classmethod
    def _normalise_skills(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return None
        seen: set[str] = set()
        result: list[str] = []
        for skill in v:
            normalised = skill.strip().lower()
            if normalised and normalised not in seen:
                seen.add(normalised)
                result.append(normalised)
        return result

    @field_validator("title", "description", mode="before")
    @classmethod
    def _strip_whitespace(cls, v: str | None) -> str | None:
        return v.strip() if v is not None else None


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class JobRead(BaseModel):
    """
    Full job representation returned by all job endpoints.

    The `embedding` column is intentionally excluded — it is an internal
    AI field not relevant to API consumers.
    """

    model_config = ORM_READ_CONFIG

    id: uuid.UUID
    title: str
    description: str
    required_skills: list[str]
    min_experience_years: float
    status: JobStatus
    created_at: datetime
    updated_at: datetime

from app.schemas.common import PaginatedResponse
JobList = PaginatedResponse[JobRead]
