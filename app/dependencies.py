"""
Centralised FastAPI dependency definitions.

Every reusable Annotated type alias for injection lives here.
Route handlers and services import from this module — never directly
from the underlying infrastructure modules.

Phases that add new injectable resources (e.g. AI engines in Phase 6)
will append new aliases to this file without altering existing ones.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings, get_settings
from app.infrastructure.database import get_db_session

# ── Database session ──────────────────────────────────────────────────────────
# Inject an AsyncSession scoped to the current HTTP request.
#
# Usage in a route or service:
#   async def my_route(db: DatabaseSession) -> ...:
DatabaseSession = Annotated[AsyncSession, Depends(get_db_session)]

# ── Application settings ───────────────────────────────────────────────────────
# Inject the singleton Settings object.
# Prefer the module-level get_settings() singleton for non-FastAPI code.
#
# Usage in a route:
#   async def my_route(settings: AppSettings) -> ...:
AppSettings = Annotated[Settings, Depends(get_settings)]

# ── Services (Phase 7) ────────────────────────────────────────────────────────

def get_job_service(session: DatabaseSession):
    from app.services.job import JobService
    return JobService(session)

def get_candidate_service(session: DatabaseSession):
    from app.services.candidate import CandidateService
    return CandidateService(session)

def get_screening_service(session: DatabaseSession):
    from app.services.screening import ScreeningService
    return ScreeningService(session)

def get_export_service(session: DatabaseSession):
    from app.services.export import ExportService
    return ExportService(session)
