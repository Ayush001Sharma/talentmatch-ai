"""
DOCX parser using python-docx.
"""

import docx

from app.ai.parsing.base import BaseParser
from app.ai.parsing.cleaner import TextCleaner
from app.exceptions import TalentMatchException


class DocxParser(BaseParser):
    """
    Extracts text from DOCX files.
    """

    def parse(self, file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            # Python-docx reads paragraphs in order naturally
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            raw_text = "\n".join(paragraphs)
            return TextCleaner.clean(raw_text)
        except Exception as e:
            raise TalentMatchException(f"Failed to parse DOCX {file_path}: {e}") from e
