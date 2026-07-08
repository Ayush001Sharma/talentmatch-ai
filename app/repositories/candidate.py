"""
Candidate repository.
"""

from collections.abc import Sequence
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candidate import Candidate
from app.repositories.base import BaseRepository


class CandidateRepository(BaseRepository[Candidate]):
    """
    Data access layer for Candidate entities.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Candidate, session)

    async def create_many(self, candidates: Sequence[Candidate]) -> Sequence[Candidate]:
        """
        Bulk create candidate records efficiently.
        """
        if not candidates:
            return []
            
        self.session.add_all(candidates)
        await self._flush_or_fail()
        return candidates
