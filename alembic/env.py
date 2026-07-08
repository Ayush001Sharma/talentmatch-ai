"""
Alembic migration environment for TalentMatch AI.

Uses SQLAlchemy 2.x async engine to run migrations via asyncio.run().
The DATABASE_URL is sourced from app.config.settings (which reads from
the .env file or environment variables) so migrations always target the
same database as the application.

All ORM models are imported via `from app.models import Base` so that
Base.metadata is fully populated for autogenerate to detect schema changes.
"""

from __future__ import annotations

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

# ── Import models to populate Base.metadata ───────────────────────────────────
# This single import registers all tables (jobs, candidates, screenings,
# screening_candidates, results) with the metadata object.
from app.models import Base  # noqa: F401  — side-effect import (metadata registration)
from app.config.settings import get_settings

# ── Alembic config object ─────────────────────────────────────────────────────
alembic_cfg = context.config

# Configure stdlib logging from alembic.ini [loggers] section.
if alembic_cfg.config_file_name is not None:
    fileConfig(alembic_cfg.config_file_name)

# Target metadata for autogenerate comparison.
target_metadata = Base.metadata


# ── Offline mode ──────────────────────────────────────────────────────────────
def run_migrations_offline() -> None:
    """
    Run migrations without a live DB connection.

    Generates SQL DDL to stdout or a file.  Useful for reviewing
    migration SQL before applying it to production.
    """
    settings = get_settings()
    context.configure(
        url=settings.DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


# ── Online mode helpers ────────────────────────────────────────────────────────
def _do_run_migrations(connection) -> None:  # type: ignore[type-arg]
    """Synchronous callback executed inside an async connection context."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """
    Run migrations against a live database using an async engine.

    A dedicated engine is created here (separate from the application
    engine in app.infrastructure.database) to avoid entangling the
    migration process with the application's connection pool lifecycle.
    """
    settings = get_settings()
    connectable = create_async_engine(settings.DATABASE_URL, echo=False)

    async with connectable.connect() as connection:
        await connection.run_sync(_do_run_migrations)

    await connectable.dispose()


# ── Entrypoint ────────────────────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
