"""
Async SQLAlchemy engine and session factory.

The engine is created once at module import using settings from the
environment. No ORM models are imported here — models live in app/models/.

Session lifecycle contract:
  - The session is provided to the caller via get_db_session().
  - The SERVICE LAYER owns transaction boundaries (session.begin()).
  - get_db_session() rolls back on any unhandled exception and always
    closes the session, regardless of outcome.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config.settings import get_settings

_settings = get_settings()

# ── Engine ────────────────────────────────────────────────────────────────────
# pool_pre_ping=True transparently reconnects stale connections from the pool.
engine = create_async_engine(
    _settings.DATABASE_URL,
    pool_size=_settings.DB_POOL_SIZE,
    max_overflow=_settings.DB_MAX_OVERFLOW,
    echo=_settings.DB_ECHO,
    pool_pre_ping=True,
)

# ── Session factory ───────────────────────────────────────────────────────────
# expire_on_commit=False keeps ORM objects usable after a commit without
# issuing an extra SELECT. Important for returning data in response schemas.
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ── Dependency ────────────────────────────────────────────────────────────────
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an AsyncSession for a single request.

    The caller (service layer) is responsible for committing via:
        async with session.begin(): ...

    On any unhandled exception the session is rolled back before closing.
    """
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
