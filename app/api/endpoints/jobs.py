"""
Jobs API endpoints.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_job_service
from app.utils.pagination import PaginationParams
from app.schemas.job import JobCreate, JobList, JobRead, JobUpdate
from app.services.job import JobService

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("", response_model=JobRead, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_in: JobCreate,
    job_service: Annotated[JobService, Depends(get_job_service)],
) -> JobRead:
    """Create a new job description."""
    job = await job_service.create_job(job_in)
    return JobRead.model_validate(job)


@router.get("", response_model=JobList)
async def list_jobs(
    job_service: Annotated[JobService, Depends(get_job_service)],
    pagination: Annotated[PaginationParams, Depends()],
) -> JobList:
    """Retrieve a paginated list of jobs."""
    jobs, total = await job_service.get_jobs(offset=pagination.offset, limit=pagination.size)
    return JobList.create(
        items=[JobRead.model_validate(job) for job in jobs],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{job_id}", response_model=JobRead)
async def get_job(
    job_id: uuid.UUID,
    job_service: Annotated[JobService, Depends(get_job_service)],
) -> JobRead:
    """Retrieve a job by ID."""
    job = await job_service.get_job(job_id)
    return JobRead.model_validate(job)


@router.patch("/{job_id}", response_model=JobRead)
async def update_job(
    job_id: uuid.UUID,
    job_in: JobUpdate,
    job_service: Annotated[JobService, Depends(get_job_service)],
) -> JobRead:
    """Update an existing job."""
    job = await job_service.update_job(job_id, job_in)
    return JobRead.model_validate(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: uuid.UUID,
    job_service: Annotated[JobService, Depends(get_job_service)],
) -> None:
    """Delete a job by ID."""
    await job_service.delete_job(job_id)
