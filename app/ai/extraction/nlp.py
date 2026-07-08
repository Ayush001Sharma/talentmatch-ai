"""
NLP Engine Singleton.
Loads spaCy and the skill PhraseMatcher exactly once.
"""

import json
from pathlib import Path
from typing import Any

import spacy
from spacy.matcher import PhraseMatcher

from app.exceptions import TalentMatchException


class NLPEngine:
    """
    Singleton NLP Engine managing spaCy and skill matchers.
    Never reloads the model.
    """

    _instance = None
    _nlp = None
    _skill_matcher = None

    def __new__(cls) -> "NLPEngine":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        """Load spaCy and build the PhraseMatcher."""
        try:
            # We disable named entity recognition here if not strictly needed
            # but we need it for Person names.
            self._nlp = spacy.load("en_core_web_sm")
        except Exception as e:
            raise TalentMatchException(f"Failed to load spaCy model: {e}") from e

        self._skill_matcher = PhraseMatcher(self._nlp.vocab, attr="LOWER")
        self._load_skills()

    def _load_skills(self) -> None:
        """Load skills from data/skills.json and add to matcher."""
        skills_path = Path("data/skills.json")
        if not skills_path.exists():
            raise TalentMatchException("Skills taxonomy data/skills.json not found.")

        with open(skills_path, "r", encoding="utf-8") as f:
            try:
                taxonomy: dict[str, list[str]] = json.load(f)
            except json.JSONDecodeError as e:
                raise TalentMatchException(f"Invalid skills JSON: {e}") from e

        patterns = []
        for category_skills in taxonomy.values():
            for skill in category_skills:
                # Normalise skill explicitly and create a spaCy doc
                skill = skill.strip()
                if skill:
                    patterns.append(self._nlp.make_doc(skill))

        if patterns:
            self._skill_matcher.add("SKILLS", patterns)

    @property
    def nlp(self) -> spacy.language.Language:
        return self._nlp

    @property
    def skill_matcher(self) -> PhraseMatcher:
        return self._skill_matcher


# Create a global instance accessor for convenience
def get_nlp_engine() -> NLPEngine:
    return NLPEngine()
