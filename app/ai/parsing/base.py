"""
Base parser interface.
"""

from abc import ABC, abstractmethod


class BaseParser(ABC):
    """
    Abstract interface for all document parsers.
    """

    @abstractmethod
    def parse(self, file_path: str) -> str:
        """
        Extract clean, normalized text from a document.

        Args:
            file_path: Path to the document file.

        Returns:
            Extracted string content.
        """
        pass
