"""
Request ID middleware.

Assigns a unique UUID to every HTTP request so that all log lines
produced during that request share a common request_id field.

Behaviour:
  - Reads the X-Request-ID header if already present (allows clients or
    upstream proxies to inject a correlation ID).
  - Generates a new UUID v4 when the header is absent.
  - Binds the ID to the structlog async-context so every log statement
    within the request automatically includes it.
  - Echoes the ID back in the X-Request-ID response header.
  - Resets the structlog context after the response so context does not
    bleed across requests on the same async worker.
"""

from __future__ import annotations

import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Stateless middleware — no instance state, safe for all concurrency models."""

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[override]
        request_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid.uuid4())

        # Bind to async-context-local storage (cleared per request below).
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        response: Response = await call_next(request)

        response.headers[REQUEST_ID_HEADER] = request_id

        # Clear context so the next request on this worker starts clean.
        structlog.contextvars.clear_contextvars()
        return response
