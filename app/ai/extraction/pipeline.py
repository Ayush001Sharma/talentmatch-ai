"""
Orchestrator for information extraction.
"""

from app.ai.extraction.extractors import (
    CertificationExtractor,
    ContactExtractor,
    EducationExtractor,
    ExperienceExtractor,
    SectionDetector,
    SkillsExtractor,
)
from app.ai.extraction.profile import ExtractedProfile


class ExtractionPipeline:
    """
    Coordinates extraction of structured data from cleaned text.
    """

    @staticmethod
    def extract(text: str) -> ExtractedProfile:
        """
        Runs all extractors and builds the ExtractedProfile.
        """
        # We can optionally use SectionDetector to isolate text,
        # but for skills and entities, running across the whole text is often safer
        # unless precision is paramount. For this pipeline, we will extract globally
        # to ensure no information is missed, except perhaps targeted logic in specific extractors.

        name = ContactExtractor.extract_name(text)
        email = ContactExtractor.extract_email(text)
        phone = ContactExtractor.extract_phone(text)

        skills = SkillsExtractor.extract(text)
        exp_years = ExperienceExtractor.extract(text)
        education = EducationExtractor.extract(text)
        certs = CertificationExtractor.extract(text)

        return ExtractedProfile(
            full_name=name,
            email=email,
            phone=phone,
            total_experience_years=exp_years,
            education=education,
            certifications=certs,
            extracted_skills=skills,
        )
