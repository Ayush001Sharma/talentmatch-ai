"""
Screening repository.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.screening import Screening
from app.repositories.base import BaseRepository


class ScreeningRepository(BaseRepository[Screening]):
    """
    Data access layer for Screening entities.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Screening, session)

    # Screening schemas exclude results and candidates from the read response
    # to keep payloads lean, so we don't need complex eager loading here.
    # Results are fetched via the ResultRepository.
