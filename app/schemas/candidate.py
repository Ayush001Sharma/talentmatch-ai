"""
Candidate request and response schemas.

Candidates are created exclusively via file upload (multipart/form-data),
not via a JSON request body.  Therefore there is no CandidateCreate schema —
FastAPI handles the upload directly in the route and the service layer
constructs the candidate record from the AI pipeline output.

ORM mapping (CandidateRead):
    Candidate.id                    → id
    Candidate.full_name             → full_name
    Candidate.email                 → email
    Candidate.phone                 → phone
    Candidate.resume_file_type      → resume_file_type
    Candidate.extracted_skills      → extracted_skills
    Candidate.total_experience_years→ total_experience_years
    Candidate.education             → education
    Candidate.certifications        → certifications
    Candidate.created_at            → created_at
    Candidate.updated_at            → updated_at

Excluded from responses (internal fields):
    Candidate.resume_file_path      — server-side storage path
    Candidate.raw_text              — could be thousands of chars
    Candidate.embedding             — 384-element float array
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORM_READ_CONFIG

FileType = Literal["pdf", "docx"]


# ---------------------------------------------------------------------------
# Candidate summary (embedded in Result responses)
# ---------------------------------------------------------------------------


class CandidateSummary(BaseModel):
    """
    Lightweight candidate representation embedded inside ResultRead.

    Contains only the fields needed to render a result row in the UI.
    Populated by eagerly loading Result.candidate in the repository.
    """

    model_config = ORM_READ_CONFIG

    id: uuid.UUID
    full_name: str
    email: str
    phone: str | None
    total_experience_years: float
    education: str | None
    extracted_skills: list[str]


# ---------------------------------------------------------------------------
# Full candidate response
# ---------------------------------------------------------------------------


class CandidateRead(BaseModel):
    """
    Full candidate profile returned by upload and list endpoints.

    Internal fields (resume_file_path, raw_text, embedding) are excluded
    to keep response payloads lean and avoid leaking storage paths.
    """

    model_config = ORM_READ_CONFIG

    id: uuid.UUID
    full_name: str = Field(description="Extracted full name")
    email: str = Field(description="Extracted email address")
    phone: str | None = Field(default=None, description="Extracted phone number")
    resume_file_type: FileType = Field(description="Uploaded file format")
    extracted_skills: list[str] = Field(description="Skills matched against taxonomy")
    total_experience_years: float = Field(
        description="Total professional experience in years"
    )
    education: str | None = Field(
        default=None, description="Highest detected education level"
    )
    certifications: list[str] = Field(
        description="Detected certification names"
    )
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Bulk upload response
# ---------------------------------------------------------------------------


class BulkUploadFailure(BaseModel):
    """Details of a single failed resume in a bulk upload."""

    filename: str = Field(description="Original uploaded filename")
    error: str = Field(description="Human-readable failure reason")


class BulkUploadResponse(BaseModel):
    """
    Response for POST /candidates/upload/bulk.

    Always returns 201.  Per-file failures are reported in `failed` rather
    than aborting the entire batch — partial success is valid.
    """

    succeeded: list[CandidateRead] = Field(
        description="Successfully ingested candidates"
    )
    failed: list[BulkUploadFailure] = Field(
        description="Files that could not be processed"
    )
    total_uploaded: int = Field(description="Total files received")
    total_succeeded: int = Field(description="Number of successful ingestions")
    total_failed: int = Field(description="Number of failed ingestions")

from app.schemas.common import PaginatedResponse
CandidateList = PaginatedResponse[CandidateRead]
