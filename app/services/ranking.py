"""
Ranking service.
"""

from app.ai.scoring.composite import CompositeScorer
from app.models.candidate import Candidate
from app.models.job import Job


class RankingService:
    """
    Business logic for ranking candidates against a job description.
    Delegates to the AI scoring orchestrator.
    """

    @staticmethod
    def rank_candidate(job: Job, candidate: Candidate) -> dict:
        """
        Rank a single candidate against a job using the AI scoring pipeline.
        Returns the data dictionary needed to construct a Result record.
        """
        result_data = CompositeScorer.score_candidate(
            job_embedding=job.embedding,
            job_skills=job.required_skills,
            job_min_experience=job.min_experience_years,
            candidate_embedding=candidate.embedding,
            candidate_skills=candidate.extracted_skills,
            candidate_experience=candidate.total_experience_years,
        )
        return result_data
