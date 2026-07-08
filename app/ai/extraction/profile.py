"""
Extracted profile structure.
"""

from pydantic import BaseModel, Field


class ExtractedProfile(BaseModel):
    """
    Structured output from the resume information extraction pipeline.
    """

    full_name: str = Field(default="Unknown Candidate")
    email: str = Field(default="")
    phone: str | None = Field(default=None)
    total_experience_years: float = Field(default=0.0)
    education: str | None = Field(default=None)
    certifications: list[str] = Field(default_factory=list)
    extracted_skills: list[str] = Field(default_factory=list)
