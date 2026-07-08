"""
Candidate ORM model — maps to the `candidates` PostgreSQL table.

A Candidate record is created once per resume upload.  It stores both
the raw extracted text (for re-processing if needed) and the structured
fields derived from the AI pipeline (skills, experience, embedding).

The embedding column stores the Sentence Transformer vector (384-dim)
as a JSON array.  Cosine similarity is computed in Python (numpy) at
screening time; no pgvector extension is required.
"""

from __future__ import annotations

from sqlalchemy import JSON, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin


class Candidate(Base, UUIDMixin, TimestampMixin):
    """Represents a job applicant and their parsed resume data."""

    __tablename__ = "candidates"

    # ── Contact information ────────────────────────────────────────────────
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True, default=None)

    # ── Resume file metadata ───────────────────────────────────────────────
    # Relative path under the UPLOAD_DIR setting (e.g. "2026/07/uuid.pdf").
    resume_file_path: Mapped[str] = mapped_column(Text, nullable=False)
    # "pdf" or "docx" — mirrors settings.ALLOWED_EXTENSIONS values.
    resume_file_type: Mapped[str] = mapped_column(String(10), nullable=False)

    # ── Parsed resume content ──────────────────────────────────────────────
    # Full text extracted from the resume file.  Preserved for re-processing.
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)

    # Normalised skill names matched against data/skills.json.
    extracted_skills: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        nullable=False,
        default=list,
    )

    # Total years of professional experience (sum of non-overlapping tenures).
    total_experience_years: Mapped[float] = mapped_column(
        Numeric(4, 1, asdecimal=False),
        nullable=False,
        default=0.0,
    )

    # Highest detected education level (e.g. "Master's", "Bachelor's", "PhD").
    education: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)

    # Certifications detected from the resume text.
    certifications: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        nullable=False,
        default=list,
    )

    # ── AI embedding ───────────────────────────────────────────────────────
    # Sentence Transformer encoding of raw_text (384-dim all-MiniLM-L6-v2).
    # NULL until the embedding pipeline has run (i.e. always set on ingest).
    embedding: Mapped[list | None] = mapped_column(JSON, nullable=True, default=None)

    def __repr__(self) -> str:
        return (
            f"<Candidate id={self.id} name={self.full_name!r} email={self.email!r}>"
        )
