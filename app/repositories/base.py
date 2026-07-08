"""
Generic base repository.

Provides common CRUD operations. All repositories inherit from this class.
Database exceptions are caught during flush and translated into domain exceptions.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from typing import Any, Generic, TypeVar

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ConflictError, NotFoundError, TalentMatchException
from app.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Base repository providing generic CRUD operations.

    Repositories never call session.commit(). Transaction management
    is exclusively the responsibility of the service layer.
    Repositories may call session.flush() to execute SQL and catch
    database constraints/errors before returning control to the service.
    """

    def __init__(self, model: type[ModelType], session: AsyncSession) -> None:
        self.model = model
        self.session = session

    async def get(self, id: uuid.UUID) -> ModelType | None:
        """Fetch a single record by its UUID primary key."""
        return await self.session.get(self.model, id)

    async def get_or_404(self, id: uuid.UUID) -> ModelType:
        """Fetch a single record or raise NotFoundError."""
        obj = await self.get(id)
        if obj is None:
            raise NotFoundError(f"{self.model.__name__} with id {id} not found.")
        return obj

    async def get_all(
        self, offset: int = 0, limit: int = 100
    ) -> Sequence[ModelType]:
        """Fetch a paginated list of records."""
        stmt = select(self.model).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count(self) -> int:
        """Count total records for pagination."""
        # A simple count over the primary key
        stmt = select(self.model.id)
        result = await self.session.execute(stmt)
        # scalar_one isn't used for count, we should use func.count
        from sqlalchemy import func
        stmt_count = select(func.count()).select_from(self.model)
        count_result = await self.session.execute(stmt_count)
        return count_result.scalar_one()

    async def create(self, obj: ModelType) -> ModelType:
        """
        Add a new record to the session and flush.
        Translates IntegrityError to ConflictError.
        """
        self.session.add(obj)
        await self._flush_or_fail()
        return obj

    async def delete(self, obj: ModelType) -> None:
        """Delete an existing record."""
        await self.session.delete(obj)
        await self._flush_or_fail()

    async def _flush_or_fail(self) -> None:
        """
        Flush the session and translate SQLAlchemy exceptions into
        safe domain exceptions.
        """
        try:
            await self.session.flush()
        except IntegrityError as e:
            raise ConflictError("Database integrity constraint violation.") from e
        except SQLAlchemyError as e:
            raise TalentMatchException("An unexpected database error occurred.") from e
