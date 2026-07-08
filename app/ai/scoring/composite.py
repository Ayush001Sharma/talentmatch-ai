"""
Composite scoring orchestrator.
"""

from typing import Any

from app.ai.scoring.recommender import RecommendationEngine
from app.ai.scoring.scorers import ExperienceScorer, KeywordScorer, SemanticScorer
from app.config.settings import get_settings


class CompositeScorer:
    """
    Orchestrates the individual scorers and applies weights from settings
    to produce the final result dictionary for the repository layer.
    """

    @staticmethod
    def score_candidate(
        job_embedding: list[float] | None,
        job_skills: list[str],
        job_min_experience: float,
        candidate_embedding: list[float] | None,
        candidate_skills: list[str],
        candidate_experience: float,
    ) -> dict[str, Any]:
        """
        Executes all scoring components and builds the data payload needed
        to construct a Result ORM model.
        """
        settings = get_settings()

        # 1. Semantic Score
        if job_embedding is not None and candidate_embedding is not None:
            semantic_score = SemanticScorer.score(job_embedding, candidate_embedding)
        else:
            semantic_score = 0.0

        # 2. Keyword Score
        kw_score, matched, missing = KeywordScorer.score(job_skills, candidate_skills)

        # 3. Experience Score
        exp_score = ExperienceScorer.score(job_min_experience, candidate_experience)

        # 4. Composite Score
        composite_score = (
            (semantic_score * settings.SEMANTIC_WEIGHT) +
            (kw_score * settings.KEYWORD_WEIGHT) +
            (exp_score * settings.EXPERIENCE_WEIGHT)
        )

        # 5. Recommendation
        recommendation = RecommendationEngine.get_recommendation(
            composite_score=composite_score,
            threshold_strong_yes=settings.THRESHOLD_STRONG_YES,
            threshold_yes=settings.THRESHOLD_YES,
            threshold_maybe=settings.THRESHOLD_MAYBE,
        )

        # 6. Build the audit trail breakdown
        breakdown = {
            "weights": {
                "semantic": settings.SEMANTIC_WEIGHT,
                "keyword": settings.KEYWORD_WEIGHT,
                "experience": settings.EXPERIENCE_WEIGHT,
            },
            "raw_scores": {
                "semantic": semantic_score,
                "keyword": kw_score,
                "experience": exp_score,
            },
            "thresholds": {
                "strong_yes": settings.THRESHOLD_STRONG_YES,
                "yes": settings.THRESHOLD_YES,
                "maybe": settings.THRESHOLD_MAYBE,
            },
            "candidate_experience_years": candidate_experience,
            "job_min_experience_years": job_min_experience,
        }

        # Return dict matching Result ORM kwargs
        return {
            "composite_score": composite_score,
            "semantic_score": semantic_score,
            "keyword_score": kw_score,
            "experience_score": exp_score,
            "matched_skills": matched,
            "missing_skills": missing,
            "recommendation": recommendation,
            "score_breakdown": breakdown,
        }
