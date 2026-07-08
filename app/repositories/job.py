"""
Job repository.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job
from app.repositories.base import BaseRepository


class JobRepository(BaseRepository[Job]):
    """
    Data access layer for Job entities.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Job, session)

    # Add specialized methods here if needed in the future.
