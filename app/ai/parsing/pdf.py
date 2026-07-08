"""
PDF parser using PyMuPDF.
"""

import fitz  # PyMuPDF

from app.ai.parsing.base import BaseParser
from app.ai.parsing.cleaner import TextCleaner
from app.exceptions import TalentMatchException


class PDFParser(BaseParser):
    """
    Extracts text from PDF files, attempting to preserve reading order.
    """

    def parse(self, file_path: str) -> str:
        try:
            text_blocks = []
            with fitz.open(file_path) as doc:
                for page in doc:
                    # extract blocks, sort by vertical (y0) then horizontal (x0) position
                    blocks = page.get_text("blocks")
                    blocks.sort(key=lambda b: (b[1], b[0]))
                    for b in blocks:
                        # blocks can include images (type 1), we only want text (type 0)
                        if b[-1] == 0:
                            text_blocks.append(b[4])

            raw_text = "\n".join(text_blocks)
            return TextCleaner.clean(raw_text)
        except Exception as e:
            raise TalentMatchException(f"Failed to parse PDF {file_path}: {e}") from e
