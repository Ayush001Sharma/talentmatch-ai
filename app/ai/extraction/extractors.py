"""
Information extractors for resume text.
"""

import re
from typing import Any

import spacy

from app.ai.extraction.nlp import get_nlp_engine
from app.ai.extraction.profile import ExtractedProfile


class SectionDetector:
    """
    Detects logical sections in a resume based on common headers.
    """

    HEADERS = {
        "experience": [r"\bexperience\b", r"\bemployment\b", r"\bwork history\b"],
        "education": [r"\beducation\b", r"\bacademic\b"],
        "skills": [r"\bskills\b", r"\btechnologies\b", r"\btools\b"],
        "certifications": [r"\bcertifications\b", r"\bcertificates\b"],
    }

    @staticmethod
    def detect_sections(text: str) -> dict[str, str]:
        """
        Splits text into logical sections.
        Returns a dict mapping section name to its content.
        Gracefully handles resumes missing sections.
        """
        # Very simple heuristic: find lines that match headers and split
        sections = {"objective": "", "experience": "", "education": "", "skills": "", "certifications": ""}
        current_section = "objective"
        
        lines = text.split('\n')
        
        for line in lines:
            line_clean = line.strip().lower()
            # If the line is short, it might be a header
            if len(line_clean) < 30:
                matched = False
                for sec, patterns in SectionDetector.HEADERS.items():
                    if any(re.search(p, line_clean) for p in patterns):
                        current_section = sec
                        matched = True
                        break
                if matched:
                    continue
            sections[current_section] += line + "\n"
            
        return {k: v.strip() for k, v in sections.items() if v.strip()}


class SkillsExtractor:
    """
    Extracts skills using spaCy PhraseMatcher.
    """

    @staticmethod
    def extract(text: str) -> list[str]:
        engine = get_nlp_engine()
        doc = engine.nlp(text)
        matches = engine.skill_matcher(doc)
        
        extracted = []
        for match_id, start, end in matches:
            span = doc[start:end]
            extracted.append(span.text.lower().strip())
            
        # Deduplicate while preserving roughly the order of appearance
        seen = set()
        deduped = []
        for skill in extracted:
            if skill not in seen:
                seen.add(skill)
                deduped.append(skill)
                
        return deduped


class ExperienceExtractor:
    """
    Extracts total years of experience.
    """

    @staticmethod
    def extract(text: str) -> float:
        """
        Uses a heuristic to find 'N+ years of experience' or simply N years.
        If not found, defaults to 0.0.
        """
        # Look for phrases like "5 years", "10+ years", "3.5 yrs"
        pattern = r'(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)'
        matches = re.findall(pattern, text.lower())
        
        if not matches:
            return 0.0
            
        try:
            # Return the maximum found, as people often state their total experience explicitly
            years = [float(m) for m in matches]
            return max(years)
        except ValueError:
            return 0.0


class EducationExtractor:
    """
    Extracts highest education level.
    """

    LEVELS = {
        r"\bph\.?d\b": "PhD",
        r"\bdoctorate\b": "PhD",
        r"\bmaster(?:'?s)?\b": "Master's",
        r"\bm\.?s\.?\b": "Master's",
        r"\bm\.?a\.?\b": "Master's",
        r"\bmb\.?a\.?\b": "MBA",
        r"\bbachelor(?:'?s)?\b": "Bachelor's",
        r"\bb\.?s\.?\b": "Bachelor's",
        r"\bb\.?a\.?\b": "Bachelor's",
        r"\bb\.?tech\b": "Bachelor's",
    }

    @staticmethod
    def extract(text: str) -> str | None:
        text_lower = text.lower()
        # Find highest level (PhD > Master's > Bachelor's)
        # We process in order of dictionary keys which happen to be roughly ordered
        for pattern, level in EducationExtractor.LEVELS.items():
            if re.search(pattern, text_lower):
                return level
        return None


class CertificationExtractor:
    """
    Extracts certification mentions.
    """

    @staticmethod
    def extract(text: str) -> list[str]:
        # Look for explicit "AWS Certified X", "Cisco X", etc.
        # A simple regex for "Certified X" or "Certification"
        pattern = r'\b((?:aws|google|microsoft|cisco|certified|certification)\s+[A-Za-z0-9\- ]{2,30})\b'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        # Cleanup
        cleaned = []
        for m in matches:
            m = m.strip()
            # Heuristic filter for noise
            if 5 < len(m) < 40 and '\n' not in m:
                cleaned.append(m)
                
        return list(set(cleaned))


class ContactExtractor:
    """
    Extracts email, phone, and name.
    """

    @staticmethod
    def extract_email(text: str) -> str:
        # Simple email regex
        match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
        return match.group(0) if match else ""

    @staticmethod
    def extract_phone(text: str) -> str | None:
        # Simple phone regex for US/International formats loosely
        match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        return match.group(0) if match else None

    @staticmethod
    def extract_name(text: str) -> str:
        """
        Use spaCy NER to find the first PERSON entity, often the candidate name.
        """
        engine = get_nlp_engine()
        # Only parse the first 500 characters where the name usually lives
        doc = engine.nlp(text[:500])
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                # Basic validation
                name = ent.text.strip().replace('\n', ' ')
                if 3 < len(name) < 40:
                    return name
        return "Unknown Candidate"
