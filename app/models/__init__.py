"""
Models package — exports all ORM models and the declarative Base.

Importing this package registers every model's Table with Base.metadata,
which is required by alembic/env.py for autogenerate to detect the full
schema.  Always import from this package, not from individual model modules.

Import order matters: Base must be imported before any model that extends it.
The association table (screening_candidates) must be imported before the
relationship that references it (Screening.candidates).
"""

from app.models.base import Base, TimestampMixin, UUIDMixin
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.result import Result
from app.models.screening import Screening, screening_candidates

__all__ = [
    "Base",
    "TimestampMixin",
    "UUIDMixin",
    "Job",
    "Candidate",
    "Screening",
    "screening_candidates",
    "Result",
]
