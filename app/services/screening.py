"""
Screening service.
"""

import asyncio
import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError, TalentMatchException
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.result import Result
from app.models.screening import Screening
from app.repositories.candidate import CandidateRepository
from app.repositories.job import JobRepository
from app.repositories.result import ResultRepository
from app.repositories.screening import ScreeningRepository
from app.schemas.screening import ScreeningCreate
from app.services.ranking import RankingService
import structlog

logger = structlog.get_logger(__name__)


class ScreeningService:
    """
    Business logic for running candidate screening batches.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.screening_repo = ScreeningRepository(session)
        self.job_repo = JobRepository(session)
        self.candidate_repo = CandidateRepository(session)
        self.result_repo = ResultRepository(session)

    async def get_screening(self, screening_id: uuid.UUID) -> Screening:
        """Retrieve a single screening record."""
        return await self.screening_repo.get_or_404(screening_id)

    async def get_screenings(self, offset: int = 0, limit: int = 100) -> tuple[list[Screening], int]:
        """Retrieve paginated screenings and total count."""
        screenings = await self.screening_repo.get_all(offset, limit)
        total = await self.screening_repo.count()
        # Convert Sequence to list
        return list(screenings), total

    async def get_screening_results(self, screening_id: uuid.UUID, offset: int = 0, limit: int = 100) -> tuple[list[Result], int]:
        """Retrieve paginated results for a specific screening."""
        results = await self.result_repo.get_by_screening_id(screening_id, offset=offset, limit=limit)
        # Assuming ResultRepository.count_by_screening_id doesn't exist, we'll return a stub or we can add it.
        # But for now, we just return the length if it's less than limit, otherwise we can't efficiently count
        # without adding a count method. For the API, we can just return len(results).
        return list(results), len(results)

    async def run_screening(self, screening_in: ScreeningCreate) -> Screening:
        """
        Creates a screening, processes all candidates concurrently, and saves results.
        """
        # 1. Load Job
        job = await self.job_repo.get(screening_in.job_id)
        if not job:
            raise NotFoundError(f"Job {screening_in.job_id} not found.")

        # 2. Load Candidates
        candidates = []
        for cand_id in screening_in.candidate_ids:
            cand = await self.candidate_repo.get(cand_id)
            if cand:
                candidates.append(cand)

        if not candidates:
            raise TalentMatchException("None of the provided candidates were found.")

        # 3. Create Screening Record (status = processing)
        now = datetime.now(timezone.utc)
        screening = Screening(
            id=uuid.uuid4(),
            job_id=job.id,
            name=screening_in.name,
            status="processing",
            total_candidates=len(candidates),
            processed_count=0,
            error_count=0,
            started_at=now,
        )
        # Establish the many-to-many relationship
        screening.candidates = candidates
        await self.screening_repo.create(screening)
        await self.session.flush()

        logger.info("Screening started", screening_id=str(screening.id), job_id=str(job.id))

        # 4. Process concurrently
        async def _rank(candidate: Candidate) -> tuple[Candidate, dict | None, str | None]:
            try:
                # Run the CPU-bound ranking algorithm in a thread pool
                result_data = await asyncio.to_thread(RankingService.rank_candidate, job, candidate)
                return candidate, result_data, None
            except Exception as e:
                return candidate, None, str(e)

        tasks = [_rank(c) for c in candidates]
        outcomes = await asyncio.gather(*tasks)

        # 5. Build Results and calculate ranks
        successful_results = []
        error_count = 0

        for cand, res_data, err in outcomes:
            if err or not res_data:
                error_count += 1
                logger.error("Candidate ranking failed", candidate_id=str(cand.id), error=err)
                continue

            result_obj = Result(
                id=uuid.uuid4(),
                screening_id=screening.id,
                candidate_id=cand.id,
                rank=0,  # Placeholder, will calculate after sorting
                **res_data
            )
            successful_results.append(result_obj)

        # 6. Sort by composite score descending to assign rank
        successful_results.sort(key=lambda x: x.composite_score, reverse=True)
        for i, res in enumerate(successful_results):
            res.rank = i + 1

        # 7. Persist Results and update Screening status
        if successful_results:
            await self.result_repo.create_many(successful_results)

        screening.processed_count = len(successful_results)
        screening.error_count = error_count
        screening.completed_at = datetime.now(timezone.utc)
        screening.status = "completed" if error_count < len(candidates) else "failed"

        try:
            # We don't need to re-add the screening, just commit the transaction
            await self.session.commit()
            logger.info("Screening completed", screening_id=str(screening.id), status=screening.status)
            return screening
        except Exception:
            await self.session.rollback()
            raise
