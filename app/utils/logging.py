"""
Structlog configuration for TalentMatch AI.

Supports two rendering modes controlled by the LOG_FORMAT setting:
  - "console"  Colored, human-readable output for local development.
  - "json"     Newline-delimited JSON for production log aggregators.

Both modes:
  - Integrate with the stdlib logging system so that third-party library
    logs (uvicorn, sqlalchemy, httpx) are formatted identically.
  - Include the async-context-local request_id bound by RequestIDMiddleware.
  - Emit timestamps in ISO-8601 / UTC.
"""

from __future__ import annotations

import logging
import sys

import structlog

from app.config.settings import Settings

# Processors applied to every log event, native and foreign alike.
_SHARED_PROCESSORS: list[structlog.types.Processor] = [
    structlog.contextvars.merge_contextvars,
    structlog.stdlib.add_logger_name,
    structlog.stdlib.add_log_level,
    structlog.stdlib.PositionalArgumentsFormatter(),
    structlog.processors.TimeStamper(fmt="iso", utc=True),
    structlog.processors.StackInfoRenderer(),
]

# Third-party loggers that are too noisy at DEBUG/INFO level.
_QUIET_LOGGERS = (
    "uvicorn.access",
    "sqlalchemy.engine",
    "sqlalchemy.pool",
    "httpx",
    "multipart.multipart",
)


def configure_logging(settings: Settings) -> None:
    """
    Configure structlog and the stdlib root logger.

    Must be called once at application startup before the first log statement.
    Calling multiple times is safe (idempotent due to cache_logger_on_first_use).
    """
    log_level: int = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    if settings.LOG_FORMAT == "json":
        renderer: structlog.types.Processor = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    # ── Structlog ─────────────────────────────────────────────────────────
    # wrap_for_formatter hands off to ProcessorFormatter for final rendering.
    structlog.configure(
        processors=[
            *_SHARED_PROCESSORS,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # ── Stdlib integration ────────────────────────────────────────────────
    # ProcessorFormatter routes foreign (stdlib) log records through the
    # same processor chain so all output looks uniform.
    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=_SHARED_PROCESSORS,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # Suppress noisy third-party loggers.
    for name in _QUIET_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
