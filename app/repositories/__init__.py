"""
Repositories package.
"""

from app.repositories.base import BaseRepository
from app.repositories.candidate import CandidateRepository
from app.repositories.job import JobRepository
from app.repositories.result import ResultRepository
from app.repositories.screening import ScreeningRepository

__all__ = [
    "BaseRepository",
    "JobRepository",
    "CandidateRepository",
    "ScreeningRepository",
    "ResultRepository",
]
