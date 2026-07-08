"""
Schemas package — exports all public schema types.

Import from here rather than from individual schema modules to keep
import paths stable if internal organisation ever changes.

Usage:
    from app.schemas import JobRead, ScreeningCreate, PaginatedResponse
"""

from app.schemas.candidate import (
    BulkUploadFailure,
    BulkUploadResponse,
    CandidateRead,
    CandidateSummary,
)
from app.schemas.common import (
    ErrorResponse,
    FieldError,
    HealthResponse,
    MessageResponse,
    PaginatedResponse,
)
from app.schemas.export import (
    EXPORT_CONTENT_TYPES,
    EXPORT_FILE_EXTENSIONS,
    ExportFormat,
)
from app.schemas.job import JobCreate, JobRead, JobStatus, JobUpdate
from app.schemas.result import (
    Recommendation,
    ResultDetailRead,
    ResultRead,
    ScoreBreakdown,
    ScoreComponents,
    ScoreThresholds,
)
from app.schemas.screening import ScreeningCreate, ScreeningRead, ScreeningStatus

__all__ = [
    # common
    "PaginatedResponse",
    "ErrorResponse",
    "FieldError",
    "HealthResponse",
    "MessageResponse",
    # job
    "JobCreate",
    "JobUpdate",
    "JobRead",
    "JobStatus",
    # candidate
    "CandidateSummary",
    "CandidateRead",
    "BulkUploadFailure",
    "BulkUploadResponse",
    # screening
    "ScreeningCreate",
    "ScreeningRead",
    "ScreeningStatus",
    # result
    "ScoreComponents",
    "ScoreThresholds",
    "ScoreBreakdown",
    "ResultRead",
    "ResultDetailRead",
    "Recommendation",
    # export
    "ExportFormat",
    "EXPORT_CONTENT_TYPES",
    "EXPORT_FILE_EXTENSIONS",
]
