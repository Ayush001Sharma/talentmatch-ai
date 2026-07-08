"""
Text cleaner utility.
"""

import re
import unicodedata


class TextCleaner:
    """
    Cleans and normalizes raw extracted text from resumes.
    """

    @staticmethod
    def clean(raw_text: str) -> str:
        """
        Normalize unicode, strip non-printable characters, 
        and consolidate whitespace.
        """
        if not raw_text:
            return ""

        # Normalize unicode (e.g. fi ligatures)
        text = unicodedata.normalize("NFKC", raw_text)

        # Remove null bytes and unprintable control chars except newlines and tabs
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)

        # Collapse multiple spaces into one
        text = re.sub(r'[ \t]+', ' ', text)

        # Collapse 3+ newlines into exactly two
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text.strip()
