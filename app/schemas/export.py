"""
Export-related type definitions.

The export endpoints return StreamingResponse (binary file downloads),
not JSON bodies, so no Pydantic request/response models are needed.
This module provides the ExportFormat literal type used by ExportService
and the route handlers to maintain a single definition for valid formats.
"""

from __future__ import annotations

from typing import Literal

# Valid export format identifiers.
# Maps directly to the URL segments:
#   /screenings/{id}/export/csv   → "csv"
#   /screenings/{id}/export/excel → "excel"
ExportFormat = Literal["csv", "excel"]

# MIME types and file extension mapping for each format.
EXPORT_CONTENT_TYPES: dict[str, str] = {
    "csv": "text/csv",
    "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}

EXPORT_FILE_EXTENSIONS: dict[str, str] = {
    "csv": "csv",
    "excel": "xlsx",
}
