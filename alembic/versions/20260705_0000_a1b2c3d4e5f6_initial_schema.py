"""Initial schema — creates all tables and indexes.

Revision ID: a1b2c3d4e5f6
Revises: None
Create Date: 2026-07-05 00:00:00.000000
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── jobs ──────────────────────────────────────────────────────────────
    op.create_table(
        "jobs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column(
            "required_skills",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column(
            "min_experience_years",
            sa.Numeric(4, 1),
            nullable=False,
            server_default="0.0",
        ),
        sa.Column("embedding", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "idx_jobs_required_skills",
        "jobs",
        ["required_skills"],
        postgresql_using="gin",
    )
    op.create_index("idx_jobs_status", "jobs", ["status"])

    # ── candidates ────────────────────────────────────────────────────────
    op.create_table(
        "candidates",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column("resume_file_path", sa.Text, nullable=False),
        sa.Column("resume_file_type", sa.String(10), nullable=False),
        sa.Column("raw_text", sa.Text, nullable=False),
        sa.Column(
            "extracted_skills",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column(
            "total_experience_years",
            sa.Numeric(4, 1),
            nullable=False,
            server_default="0.0",
        ),
        sa.Column("education", sa.Text, nullable=True),
        sa.Column(
            "certifications",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column("embedding", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("idx_candidates_email", "candidates", ["email"], unique=True)
    op.create_index(
        "idx_candidates_skills",
        "candidates",
        ["extracted_skills"],
        postgresql_using="gin",
    )

    # ── screenings ────────────────────────────────────────────────────────
    op.create_table(
        "screenings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "job_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("jobs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "total_candidates",
            sa.Integer,
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "processed_count",
            sa.Integer,
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "error_count",
            sa.Integer,
            nullable=False,
            server_default="0",
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("idx_screenings_job_id", "screenings", ["job_id"])
    op.create_index("idx_screenings_status", "screenings", ["status"])

    # ── screening_candidates (junction) ───────────────────────────────────
    op.create_table(
        "screening_candidates",
        sa.Column(
            "screening_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("screenings.id", ondelete="CASCADE"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "candidate_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("candidates.id", ondelete="CASCADE"),
            primary_key=True,
            nullable=False,
        ),
    )

    # ── results ───────────────────────────────────────────────────────────
    op.create_table(
        "results",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "screening_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("screenings.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "candidate_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("candidates.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("rank", sa.Integer, nullable=False),
        sa.Column("composite_score", sa.Numeric(6, 4), nullable=False),
        sa.Column("semantic_score", sa.Numeric(6, 4), nullable=False),
        sa.Column("keyword_score", sa.Numeric(6, 4), nullable=False),
        sa.Column("experience_score", sa.Numeric(6, 4), nullable=False),
        sa.Column(
            "matched_skills",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column(
            "missing_skills",
            postgresql.ARRAY(sa.String()),
            nullable=False,
            server_default="{}",
        ),
        sa.Column("recommendation", sa.String(20), nullable=False),
        sa.Column(
            "score_breakdown",
            postgresql.JSON(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("idx_results_screening_id", "results", ["screening_id"])
    op.create_index("idx_results_candidate_id", "results", ["candidate_id"])
    op.create_index(
        "idx_results_screening_rank",
        "results",
        ["screening_id", "rank"],
    )


def downgrade() -> None:
    # Drop in reverse dependency order.
    op.drop_table("results")
    op.drop_table("screening_candidates")
    op.drop_table("screenings")
    op.drop_table("candidates")
    op.drop_table("jobs")
