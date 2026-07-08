"""
Screening ORM model and screening_candidates association table.

A Screening is an immutable record representing one batch run of the
AI ranking pipeline for a specific job against a set of candidates.
Each run always creates a new Screening — previous results are never
overwritten (append-only by design).

The screening_candidates Table (not a mapped class) is a pure junction
table with only a composite primary key.  It is defined here because
Screening owns the many-to-many relationship.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.candidate import Candidate
    from app.models.job import Job
    from app.models.result import Result


# ── Association table (junction — no extra columns) ───────────────────────────
screening_candidates = Table(
    "screening_candidates",
    Base.metadata,
    Column(
        "screening_id",
        PGUUID(as_uuid=True),
        ForeignKey("screenings.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    ),
    Column(
        "candidate_id",
        PGUUID(as_uuid=True),
        ForeignKey("candidates.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    ),
)


# ── Screening model ────────────────────────────────────────────────────────────
class Screening(Base, UUIDMixin, TimestampMixin):
    """One batch screening run of a job against a set of candidates."""

    __tablename__ = "screenings"

    # Foreign key to the job being screened against.
    job_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Human-readable label assigned by the user at creation time.
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Pipeline execution state.
    # Values: "pending" → "processing" → "completed" | "failed"
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending",
        server_default="pending",
    )

    # Candidate counters — updated by ScreeningService during execution.
    total_candidates: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    processed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    error_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    # Wall-clock timestamps for the pipeline execution window.
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    # ── Relationships ──────────────────────────────────────────────────────
    job: Mapped[Job] = relationship("Job", back_populates="screenings", lazy="select")

    # Many-to-many: candidates included in this screening batch.
    candidates: Mapped[list[Candidate]] = relationship(
        "Candidate",
        secondary=screening_candidates,
        lazy="select",
    )

    # One-to-many: ranked results produced by this screening.
    results: Mapped[list[Result]] = relationship(
        "Result",
        back_populates="screening",
        cascade="all, delete-orphan",
        lazy="select",
        order_by="Result.rank",
    )

    def __repr__(self) -> str:
        return (
            f"<Screening id={self.id} name={self.name!r} status={self.status!r}>"
        )
