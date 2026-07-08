"""
Parser factory for document types.
"""

from app.ai.parsing.base import BaseParser
from app.ai.parsing.docx_parser import DocxParser
from app.ai.parsing.pdf import PDFParser
from app.exceptions import TalentMatchException
from app.schemas.candidate import FileType


class ParserFactory:
    """
    Factory for retrieving the appropriate parser for a given file type.
    """

    @staticmethod
    def get_parser(file_type: FileType) -> BaseParser:
        """
        Return the parser for the specified file type.
        """
        if file_type == "pdf":
            return PDFParser()
        elif file_type == "docx":
            return DocxParser()
        else:
            # We fail gracefully as per the requirements.
            raise TalentMatchException(f"Unsupported file type: {file_type}")

    @staticmethod
    def parse_file(file_path: str, file_type: FileType) -> str:
        """
        Convenience method to resolve parser and extract text in one shot.
        """
        parser = ParserFactory.get_parser(file_type)
        return parser.parse(file_path)
