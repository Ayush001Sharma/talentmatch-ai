"""
Domain exception hierarchy for TalentMatch AI.

All exceptions are raised by services and repositories and caught by the
global exception handlers registered in app.api.middleware.error_handler.
Every exception carries a human-readable message safe to surface in API
responses (no internal stack traces or DB messages).
"""


class TalentMatchException(Exception):
    """Base class for all application-level exceptions."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundError(TalentMatchException):
    """Raised when a requested resource does not exist. → HTTP 404."""


class ConflictError(TalentMatchException):
    """Raised on uniqueness constraint violations. → HTTP 409."""


class BusinessRuleViolationError(TalentMatchException):
    """Raised when a business rule is broken (e.g. batch > 100). → HTTP 422."""


class FileStorageError(TalentMatchException):
    """Raised on file I/O failures (save / delete). → HTTP 500."""


class ParseError(TalentMatchException):
    """Raised when a resume file cannot be parsed. → HTTP 422."""


class AIServiceError(TalentMatchException):
    """Raised when an AI model call fails unexpectedly. → HTTP 503."""
