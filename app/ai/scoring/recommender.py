"""
Recommendation engine.
"""

from app.schemas.result import Recommendation


class RecommendationEngine:
    """
    Determines hiring recommendation based on composite score
    and thresholds from settings.
    """

    @staticmethod
    def get_recommendation(
        composite_score: float, 
        threshold_strong_yes: float, 
        threshold_yes: float, 
        threshold_maybe: float
    ) -> Recommendation:
        """
        Produce a categorical recommendation.
        """
        if composite_score >= threshold_strong_yes:
            return "strong_yes"
        elif composite_score >= threshold_yes:
            return "yes"
        elif composite_score >= threshold_maybe:
            return "maybe"
        else:
            return "no"
