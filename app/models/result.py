"""
Result ORM model — maps to the `results` PostgreSQL table.

A Result record captures the complete AI scoring output for one
(screening, candidate) pair.  Results are immutable — they are
created in bulk at the end of a screening run and never updated.

The score_breakdown JSON column stores a full per-dimension audit
trail so results remain interpretable independently of the scoring
code that produced them.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, JSON, Numeric, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.candidate import Candidate
    from app.models.screening import Screening


class Result(Base, UUIDMixin, TimestampMixin):
    """AI scoring result for a single candidate within a screening batch."""

    __tablename__ = "results"

    # ── Foreign keys ───────────────────────────────────────────────────────
    screening_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("screenings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    candidate_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ── Ranking ────────────────────────────────────────────────────────────
    # 1-indexed rank within the screening (1 = best match).
    rank: Mapped[int] = mapped_column(Integer, nullable=False)

    # ── Scores (all in [0.0, 1.0]) ────────────────────────────────────────
    # Weighted aggregate of the three component scores.
    composite_score: Mapped[float] = mapped_column(
        Numeric(6, 4, asdecimal=False), nullable=False
    )
    # Cosine similarity between job embedding and candidate embedding.
    semantic_score: Mapped[float] = mapped_column(
        Numeric(6, 4, asdecimal=False), nullable=False
    )
    # Fraction of required job skills found in the candidate's skill set.
    keyword_score: Mapped[float] = mapped_column(
        Numeric(6, 4, asdecimal=False), nullable=False
    )
    # Rule-based score derived from years of experience vs. job requirement.
    experience_score: Mapped[float] = mapped_column(
        Numeric(6, 4, asdecimal=False), nullable=False
    )

    # ── Skill gap analysis ────────────────────────────────────────────────
    matched_skills: Mapped[list[str]] = mapped_column(
        ARRAY(String), nullable=False, default=list
    )
    missing_skills: Mapped[list[str]] = mapped_column(
        ARRAY(String), nullable=False, default=list
    )

    # ── Recommendation ────────────────────────────────────────────────────
    # Derived from composite_score vs. configurable thresholds.
    # Values: "strong_yes" | "yes" | "maybe" | "no"
    recommendation: Mapped[str] = mapped_column(String(20), nullable=False)

    # ── Audit trail ───────────────────────────────────────────────────────
    # Full per-dimension breakdown stored at scoring time.
    # Schema: {
    #   "weights": {"semantic": float, "keyword": float, "experience": float},
    #   "raw_scores": {"semantic": float, "keyword": float, "experience": float},
    #   "thresholds": {"strong_yes": float, "yes": float, "maybe": float},
    #   "candidate_experience_years": float,
    #   "job_min_experience_years": float,
    # }
    score_breakdown: Mapped[dict] = mapped_column(
        JSON, nullable=False, default=dict
    )

    # ── Relationships ──────────────────────────────────────────────────────
    screening: Mapped[Screening] = relationship(
        "Screening", back_populates="results", lazy="select"
    )
    candidate: Mapped[Candidate] = relationship(
        "Candidate", lazy="select"
    )

    def __repr__(self) -> str:
        return (
            f"<Result id={self.id} rank={self.rank} "
            f"composite={self.composite_score:.4f} rec={self.recommendation!r}>"
        )
