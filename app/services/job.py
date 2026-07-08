"""
Job service.
"""

import uuid
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.matching.embedding import get_embedding_engine
from app.exceptions import NotFoundError
from app.models.job import Job
from app.repositories.job import JobRepository
from app.schemas.job import JobCreate, JobUpdate
import structlog

logger = structlog.get_logger(__name__)


class JobService:
    """
    Business logic for Job management.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = JobRepository(session)

    async def get_job(self, job_id: uuid.UUID) -> Job:
        """Retrieve a single job."""
        return await self.repo.get_or_404(job_id)

    async def get_jobs(self, offset: int = 0, limit: int = 100) -> tuple[Sequence[Job], int]:
        """Retrieve paginated jobs and total count."""
        jobs = await self.repo.get_all(offset, limit)
        total = await self.repo.count()
        return jobs, total

    async def create_job(self, job_in: JobCreate) -> Job:
        """Create a new job, generate embedding, and persist."""
        # Generate semantic embedding for the job description
        emb_engine = get_embedding_engine()
        embedding_array = emb_engine.encode([job_in.description])
        embedding = embedding_array[0].tolist() if embedding_array.size > 0 else []

        job = Job(
            id=uuid.uuid4(),
            title=job_in.title,
            description=job_in.description,
            required_skills=job_in.required_skills,
            min_experience_years=job_in.min_experience_years,
            status=job_in.status,
            embedding=embedding,
        )

        try:
            await self.repo.create(job)
            await self.session.commit()
            logger.info("Job created", job_id=str(job.id), title=job.title)
            return job
        except Exception:
            await self.session.rollback()
            raise

    async def update_job(self, job_id: uuid.UUID, job_in: JobUpdate) -> Job:
        """Update an existing job. Regenerates embedding if description changes."""
        job = await self.repo.get_or_404(job_id)

        update_data = job_in.model_dump(exclude_unset=True)
        if not update_data:
            return job

        description_changed = "description" in update_data

        for field, value in update_data.items():
            setattr(job, field, value)

        if description_changed:
            emb_engine = get_embedding_engine()
            embedding_array = emb_engine.encode([job.description])
            job.embedding = embedding_array[0].tolist() if embedding_array.size > 0 else []

        try:
            # We don't need to call repo.update since the object is attached to the session
            await self.session.commit()
            logger.info("Job updated", job_id=str(job.id))
            return job
        except Exception:
            await self.session.rollback()
            raise

    async def delete_job(self, job_id: uuid.UUID) -> None:
        """Delete a job."""
        job = await self.repo.get_or_404(job_id)
        try:
            await self.repo.delete(job)
            await self.session.commit()
            logger.info("Job deleted", job_id=str(job.id))
        except Exception:
            await self.session.rollback()
            raise
