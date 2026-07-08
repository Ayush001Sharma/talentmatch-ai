"""
Candidate service.
"""

import asyncio
import os
import shutil
import uuid
from collections.abc import Sequence
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.extraction.pipeline import ExtractionPipeline
from app.ai.matching.embedding import get_embedding_engine
from app.ai.parsing.factory import ParserFactory
from app.config.settings import get_settings
from app.exceptions import ConflictError
from app.models.candidate import Candidate
from app.repositories.candidate import CandidateRepository
from app.schemas.candidate import BulkUploadFailure, BulkUploadResponse, CandidateRead
from app.schemas.candidate import FileType
import structlog

logger = structlog.get_logger(__name__)


class CandidateService:
    """
    Business logic for Candidate ingestion and management.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = CandidateRepository(session)
        self.settings = get_settings()

    async def get_candidate(self, candidate_id: uuid.UUID) -> Candidate:
        """Retrieve a single candidate."""
        return await self.repo.get_or_404(candidate_id)

    async def get_candidates(self, offset: int = 0, limit: int = 100) -> tuple[Sequence[Candidate], int]:
        """Retrieve paginated candidates and total count."""
        candidates = await self.repo.get_all(offset, limit)
        total = await self.repo.count()
        return candidates, total

    def _store_file(self, filename: str, content: bytes) -> str:
        """Store uploaded file to disk and return the path."""
        # Hardcoded upload dir for simplicity, normally from settings.
        # But we will use a local relative directory.
        upload_dir = Path("uploads")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Ensure unique filename to prevent overwrites
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = upload_dir / unique_filename
        
        with open(file_path, "wb") as f:
            f.write(content)
            
        return str(file_path)

    async def process_single_resume(self, filename: str, file_type: FileType, content: bytes) -> Candidate:
        """
        Process a single resume: store, parse, extract, encode, persist.
        Raises ConflictError if the email already exists.
        """
        file_path = self._store_file(filename, content)
        
        try:
            # 1. Parse
            raw_text = ParserFactory.parse_file(file_path, file_type)
            
            # 2. Extract
            profile = ExtractionPipeline.extract(raw_text)
            
            # 3. Embed
            emb_engine = get_embedding_engine()
            embedding_array = emb_engine.encode([raw_text])
            embedding = embedding_array[0].tolist() if embedding_array.size > 0 else []

            # 4. Create Entity
            candidate = Candidate(
                id=uuid.uuid4(),
                full_name=profile.full_name,
                email=profile.email or f"{uuid.uuid4().hex}@unknown.com",  # Fallback for UNIQUE constraint
                phone=profile.phone,
                resume_file_path=file_path,
                resume_file_type=file_type,
                raw_text=raw_text,
                extracted_skills=profile.extracted_skills,
                total_experience_years=profile.total_experience_years,
                education=profile.education,
                certifications=profile.certifications,
                embedding=embedding,
            )

            # 5. Persist
            await self.repo.create(candidate)
            await self.session.commit()
            
            logger.info("Candidate parsed and persisted", candidate_id=str(candidate.id), email=candidate.email)
            return candidate

        except Exception as e:
            await self.session.rollback()
            # If the DB fails, we might want to clean up the file
            if os.path.exists(file_path):
                os.remove(file_path)
            raise

    async def process_bulk_resumes(self, files: list[tuple[str, FileType, bytes]]) -> BulkUploadResponse:
        """
        Process multiple resumes concurrently.
        Partial failures do not abort the batch.
        """
        # Truncate to max bulk upload limit
        files = files[:self.settings.MAX_BULK_UPLOAD]
        
        # We process each resume independently because each has its own transaction boundary.
        # Note: Since AsyncSession is not thread/coroutine-safe for concurrent operations
        # within the SAME transaction/session, we must either process sequentially,
        # or have the API route spawn new sessions per file. 
        # For simplicity and correctness with a single shared session, we process sequentially.
        # Alternatively, we gather but we need separate sessions. 
        # Since we receive one session here, we MUST process sequentially to avoid DB errors.
        
        succeeded = []
        failed = []

        for filename, file_type, content in files:
            try:
                candidate = await self.process_single_resume(filename, file_type, content)
                # Convert to Pydantic schema for the response
                succeeded.append(CandidateRead.model_validate(candidate))
            except ConflictError as e:
                failed.append(BulkUploadFailure(filename=filename, error="Duplicate email address."))
            except Exception as e:
                failed.append(BulkUploadFailure(filename=filename, error=str(e)))
                
        return BulkUploadResponse(
            succeeded=succeeded,
            failed=failed,
            total_uploaded=len(files),
            total_succeeded=len(succeeded),
            total_failed=len(failed),
        )
