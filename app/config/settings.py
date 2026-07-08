"""
Application settings loaded from environment variables / .env file.

All configuration for every layer of the application lives here.
Pydantic-settings validates types and constraints at process startup,
so misconfiguration is caught immediately rather than at runtime.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ────────────────────────────────────────────────────────
    APP_NAME: str = "TalentMatch AI"
    APP_ENV: Literal["development", "testing", "production"] = "development"
    DEBUG: bool = False

    # ── Database ───────────────────────────────────────────────────────────
    DATABASE_URL: str = (
        "postgresql+asyncpg://talentmatch:talentmatch_secret@localhost:5432/talentmatch"
    )
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_ECHO: bool = False

    # ── File Storage ───────────────────────────────────────────────────────
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: list[str] = ["pdf", "docx"]
    MAX_BULK_UPLOAD: int = 100

    # ── AI Models ──────────────────────────────────────────────────────────
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    SPACY_MODEL: str = "en_core_web_sm"
    SKILLS_FILE_PATH: str = "data/skills.json"

    # ── Scoring Weights (must sum to 1.0) ──────────────────────────────────
    SEMANTIC_WEIGHT: float = 0.50
    KEYWORD_WEIGHT: float = 0.30
    EXPERIENCE_WEIGHT: float = 0.20

    # ── Recommendation Thresholds ──────────────────────────────────────────
    THRESHOLD_STRONG_YES: float = 0.80
    THRESHOLD_YES: float = 0.60
    THRESHOLD_MAYBE: float = 0.40

    # ── Pagination ─────────────────────────────────────────────────────────
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # ── Logging ────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: Literal["json", "console"] = "console"

    # ── CORS ───────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # ── Computed properties ────────────────────────────────────────────────
    @property
    def max_file_size_bytes(self) -> int:
        """Maximum allowed upload size in bytes."""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    # ── Validators ─────────────────────────────────────────────────────────
    @model_validator(mode="after")
    def _validate_scoring_weights(self) -> "Settings":
        """Fail fast at startup if scoring weights do not sum to 1.0."""
        total = round(
            self.SEMANTIC_WEIGHT + self.KEYWORD_WEIGHT + self.EXPERIENCE_WEIGHT, 6
        )
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                "SEMANTIC_WEIGHT + KEYWORD_WEIGHT + EXPERIENCE_WEIGHT must equal 1.0, "
                f"got {total:.6f}"
            )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the singleton Settings instance (cached after first call)."""
    return Settings()
