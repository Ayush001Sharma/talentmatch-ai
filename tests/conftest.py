"""
Global pytest fixtures and configuration.
"""
import asyncio
import sys
import tempfile
from collections.abc import AsyncGenerator, Generator
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
import sqlalchemy
import sqlalchemy.dialects.postgresql
from httpx import AsyncClient

# ---------------------------------------------------------------------------
# 1. Patch PostgreSQL specific types for SQLite in-memory testing
# ---------------------------------------------------------------------------
# We must patch this BEFORE importing any models
class MockArray(sqlalchemy.TypeDecorator):
    impl = sqlalchemy.JSON
    cache_ok = True
    def __init__(self, *args, **kwargs):
        super().__init__()

sqlalchemy.dialects.postgresql.ARRAY = lambda x: MockArray()

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import Settings, get_settings
from app.dependencies import get_db_session
from app.infrastructure.database import engine as real_engine
from app.main import app
from app.models.base import Base

# Ensure all models are registered in Base.metadata
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.result import Result
from app.models.screening import Screening

# ---------------------------------------------------------------------------
# Test settings
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def test_upload_dir() -> Generator[str, None, None]:
    """Provide a temporary directory for file uploads during tests."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir

@pytest.fixture(scope="session")
def test_settings(test_upload_dir: str) -> Settings:
    """Override settings for tests."""
    return Settings(
        APP_ENV="testing",
        UPLOAD_DIR=test_upload_dir,
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
        LOG_LEVEL="error",  # Keep test output clean
    )

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

@pytest_asyncio.fixture(scope="function")
async def db_engine():
    """Provide a fresh in-memory SQLite engine per test."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest_asyncio.fixture(scope="function")
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a fresh database session per test."""
    async_session = async_sessionmaker(
        db_engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
    )
    async with async_session() as session:
        yield session

# ---------------------------------------------------------------------------
# FastAPI Test Client
# ---------------------------------------------------------------------------

@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession, test_settings: Settings) -> AsyncGenerator[AsyncClient, None]:
    """Provide a FastAPI test client with dependencies overridden."""
    app.dependency_overrides[get_settings] = lambda: test_settings
    
    async def override_get_db():
        yield db_session
        
    app.dependency_overrides[get_db_session] = override_get_db
    
    from httpx import ASGITransport
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
        
    app.dependency_overrides.clear()

# ---------------------------------------------------------------------------
# AI Engine Mocks (Deterministic and Fast)
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def mock_ai_engines():
    """Mock the AI engines for all tests to be fast and deterministic."""
    import numpy as np
    from app.ai.matching.embedding import EmbeddingEngine
    from app.ai.extraction.pipeline import ExtractionPipeline
    from app.ai.extraction.profile import ExtractedProfile
    from app.ai.parsing import ParserFactory

    with patch.object(EmbeddingEngine, "encode") as mock_encode, \
         patch.object(ExtractionPipeline, "extract") as mock_process, \
         patch.object(ParserFactory, "get_parser") as mock_get_parser:
         
        # Return a normalized 384-dimensional vector
        vec = np.zeros((1, 384), dtype=np.float32)
        vec[0][0] = 1.0
        mock_encode.return_value = vec
        
        # Mock Parser
        mock_parser_instance = MagicMock()
        mock_parser_instance.parse.return_value = "Extracted resume text mock"
        mock_get_parser.return_value = mock_parser_instance
        
        # Default mock returns
        mock_process.return_value = ExtractedProfile(
            full_name="Test User",
            email="test@example.com",
            phone="+1234567890",
            skills=["python", "fastapi", "postgresql"],
            experience_years=5.0,
            education="Bachelor's",
            certifications=["AWS Certified Developer"]
        )
        
        yield
