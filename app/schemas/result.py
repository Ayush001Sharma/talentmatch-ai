"""
Result request and response schemas.

Results are read-only — they are created in bulk by the screening pipeline
and never modified.  Therefore only response schemas are defined here.

ORM mapping (ResultRead):
    Result.id               → id
    Result.screening_id     → screening_id
    Result.candidate_id     → candidate_id
    Result.rank             → rank
    Result.composite_score  → composite_score
    Result.semantic_score   → semantic_score
    Result.keyword_score    → keyword_score
    Result.experience_score → experience_score
    Result.matched_skills   → matched_skills
    Result.missing_skills   → missing_skills
    Result.recommendation   → recommendation   (Literal)
    Result.candidate        → candidate        (CandidateSummary — eager load required)
    Result.created_at       → created_at
    Result.score_breakdown  → excluded from ResultRead, included in ResultDetailRead

Note: repositories must use selectinload(Result.candidate) so that
`candidate` is populated before Pydantic accesses it via from_attributes.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.candidate import CandidateSummary
from app.schemas.common import ORM_READ_CONFIG

Recommendation = Literal["strong_yes", "yes", "maybe", "no"]


# ---------------------------------------------------------------------------
# Score breakdown (typed representation of the JSON audit column)
# ---------------------------------------------------------------------------


class ScoreComponents(BaseModel):
    """Per-dimension score values or weights (all in [0.0, 1.0])."""

    semantic: float = Field(ge=0.0, le=1.0)
    keyword: float = Field(ge=0.0, le=1.0)
    experience: float = Field(ge=0.0, le=1.0)


class ScoreThresholds(BaseModel):
    """Recommendation threshold values used at scoring time."""

    strong_yes: float = Field(ge=0.0, le=1.0)
    yes: float = Field(ge=0.0, le=1.0)
    maybe: float = Field(ge=0.0, le=1.0)


class ScoreBreakdown(BaseModel):
    """
    Typed representation of Result.score_breakdown (JSON column).

    Stored verbatim at scoring time so that results remain fully
    interpretable even if weights or thresholds change later.

    extra="allow" ensures future additions to the breakdown do not
    cause validation failures when reading older or newer records.
    """

    model_config = {"extra": "allow"}

    weights: ScoreComponents = Field(
        description="Scoring weights applied at run time"
    )
    raw_scores: ScoreComponents = Field(
        description="Un-weighted per-dimension scores"
    )
    thresholds: ScoreThresholds = Field(
        description="Recommendation thresholds applied at run time"
    )
    candidate_experience_years: float = Field(
        ge=0.0,
        description="Total candidate experience at time of scoring",
    )
    job_min_experience_years: float = Field(
        ge=0.0,
        description="Job minimum experience requirement at time of scoring",
    )


# ---------------------------------------------------------------------------
# Result list item (returned by paginated /results endpoint)
# ---------------------------------------------------------------------------


class ResultRead(BaseModel):
    """
    Ranked result for a single candidate within a screening.

    Includes an embedded CandidateSummary to avoid requiring the client
    to issue a separate GET /candidates/{id} request per result row.

    Repositories must eagerly load Result.candidate before this schema
    is constructed (use selectinload or joinedload in the query).

    updated_at is excluded: results are immutable by design.
    """

    model_config = ORM_READ_CONFIG

    id: uuid.UUID
    screening_id: uuid.UUID
    candidate_id: uuid.UUID

    # Ranking within the screening batch (1 = best match).
    rank: int = Field(ge=1, description="1-indexed rank within the screening batch")

    # Scores — all normalised to [0.0, 1.0].
    composite_score: float = Field(ge=0.0, le=1.0, description="Weighted aggregate score")
    semantic_score: float = Field(ge=0.0, le=1.0, description="Semantic similarity score")
    keyword_score: float = Field(ge=0.0, le=1.0, description="Skill keyword match score")
    experience_score: float = Field(ge=0.0, le=1.0, description="Experience match score")

    # Skill gap analysis.
    matched_skills: list[str] = Field(description="Skills present in both JD and resume")
    missing_skills: list[str] = Field(description="JD skills absent from the resume")

    # AI recommendation.
    recommendation: Recommendation = Field(
        description="Hiring recommendation derived from composite score and thresholds"
    )

    # Embedded candidate data (populated via eager-loaded relationship).
    candidate: CandidateSummary

    created_at: datetime


# ---------------------------------------------------------------------------
# Result detail (returned by single /results/{id} endpoint)
# ---------------------------------------------------------------------------


class ResultDetailRead(ResultRead):
    """
    Extended result response including the full score audit trail.

    Returned only for the single-result endpoint to avoid bloating
    paginated list responses with large JSON objects.
    """

    score_breakdown: dict[str, Any] = Field(
        description=(
            "Full per-dimension scoring audit trail.  "
            "Conforms to the ScoreBreakdown schema."
        )
    )

from app.schemas.common import PaginatedResponse
ResultList = PaginatedResponse[ResultRead]
