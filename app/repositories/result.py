"""
Result repository.
"""

import uuid
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.result import Result
from app.repositories.base import BaseRepository


class ResultRepository(BaseRepository[Result]):
    """
    Data access layer for Result entities.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Result, session)

    async def create_many(self, results: Sequence[Result]) -> Sequence[Result]:
        """
        Bulk create screening results efficiently.
        """
        if not results:
            return []
            
        self.session.add_all(results)
        await self._flush_or_fail()
        return results

    async def get_by_screening_id(
        self, screening_id: uuid.UUID, offset: int = 0, limit: int = 100
    ) -> Sequence[Result]:
        """
        Fetch paginated results for a specific screening.
        Eagerly loads the candidate relationship as required by ResultRead schema.
        """
        stmt = (
            select(Result)
            .where(Result.screening_id == screening_id)
            .options(selectinload(Result.candidate))
            .order_by(Result.rank.asc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_by_screening_id(self, screening_id: uuid.UUID) -> int:
        """Count total results for a specific screening."""
        stmt = select(func.count()).select_from(Result).where(Result.screening_id == screening_id)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def get_with_candidate(self, result_id: uuid.UUID) -> Result | None:
        """
        Fetch a single result by ID, eagerly loading the candidate.
        Used for the single detail endpoint.
        """
        stmt = (
            select(Result)
            .where(Result.id == result_id)
            .options(selectinload(Result.candidate))
        )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()
