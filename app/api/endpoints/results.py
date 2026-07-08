"""
Results API endpoints.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_screening_service
from app.utils.pagination import PaginationParams
from app.schemas.result import ResultList, ResultRead
from app.services.screening import ScreeningService

router = APIRouter(prefix="/screenings/{screening_id}/results", tags=["Results"])


@router.get("", response_model=ResultList)
async def list_results(
    screening_id: uuid.UUID,
    screening_service: Annotated[ScreeningService, Depends(get_screening_service)],
    pagination: Annotated[PaginationParams, Depends()],
) -> ResultList:
    """Retrieve a paginated list of ranked results for a specific screening."""
    # Ensure screening exists
    await screening_service.get_screening(screening_id)
    
    results, total = await screening_service.get_screening_results(
        screening_id=screening_id,
        offset=pagination.offset,
        limit=pagination.size,
    )
    
    return ResultList.create(
        items=[ResultRead.model_validate(r) for r in results],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )
