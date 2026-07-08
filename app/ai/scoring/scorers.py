"""
Independent scoring engines.
"""

from typing import Any

from app.ai.matching.embedding import get_embedding_engine


class SemanticScorer:
    """
    Computes semantic similarity between job embedding and candidate embedding.
    """
    @staticmethod
    def score(job_embedding: list[float], candidate_embedding: list[float]) -> float:
        engine = get_embedding_engine()
        return engine.compute_similarity(job_embedding, candidate_embedding)


class KeywordScorer:
    """
    Computes hard keyword matching score.
    Returns score (0-1), matched skills, and missing skills.
    """
    @staticmethod
    def score(job_skills: list[str], candidate_skills: list[str]) -> tuple[float, list[str], list[str]]:
        if not job_skills:
            # If the job has no required skills, default to a perfect score.
            return 1.0, [], []
            
        job_set = set(job_skills)
        cand_set = set(candidate_skills)
        
        matched = list(job_set.intersection(cand_set))
        missing = list(job_set.difference(cand_set))
        
        score = len(matched) / len(job_set)
        
        return score, matched, missing


class ExperienceScorer:
    """
    Computes experience match score.
    """
    @staticmethod
    def score(job_min_experience: float, candidate_experience: float) -> float:
        if job_min_experience <= 0:
            return 1.0
            
        if candidate_experience >= job_min_experience:
            return 1.0
            
        # Linear decay if candidate falls short, bounded at 0.
        score = candidate_experience / job_min_experience
        return max(0.0, score)
