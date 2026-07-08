"""
Exports API endpoints.
"""

import io
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.dependencies import get_export_service
from app.schemas.export import ExportFormat
from app.services.export import ExportService

router = APIRouter(prefix="/screenings/{screening_id}/exports", tags=["Exports"])


@router.get("")
async def export_results(
    screening_id: uuid.UUID,
    format: ExportFormat,
    export_service: Annotated[ExportService, Depends(get_export_service)],
) -> StreamingResponse:
    """Export the ranked results of a screening as a CSV or Excel file."""
    # Generate binary content
    content = await export_service.generate_export(screening_id, format)
    
    # Create StreamingResponse
    stream = io.BytesIO(content)
    
    media_type = "text/csv" if format == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    ext = "csv" if format == "csv" else "xlsx"
    filename = f"screening_{screening_id}_export.{ext}"
    
    return StreamingResponse(
        stream,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
