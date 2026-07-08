"""
Job ORM model — maps to the `jobs` PostgreSQL table.

A Job represents a single job description against which candidates
are screened.  The embedding column stores the Sentence Transformer
vector (list[float], 384-dim) serialised as a JSON array so that
no pgvector extension is required.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import JSON, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.screening import Screening


class Job(Base, UUIDMixin, TimestampMixin):
    """Represents a job description and its extracted metadata."""

    __tablename__ = "jobs"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Normalised skill tags extracted from the job description.
    required_skills: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        nullable=False,
        default=list,
    )

    # Minimum years of experience required (0.0 means no requirement).
    min_experience_years: Mapped[float] = mapped_column(
        Numeric(4, 1, asdecimal=False),
        nullable=False,
        default=0.0,
    )

    # Sentence Transformer encoding of (title + description + skills).
    # Stored as a JSON array of floats (384-dim).  NULL until first computed.
    embedding: Mapped[list | None] = mapped_column(JSON, nullable=True, default=None)

    # Lifecycle status of the job posting.
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="active",
    )

    # ── Relationships ──────────────────────────────────────────────────────
    screenings: Mapped[list[Screening]] = relationship(
        "Screening",
        back_populates="job",
        cascade="all, delete-orphan",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Job id={self.id} title={self.title!r} status={self.status!r}>"
