"""
Screenings API endpoints.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.dependencies import get_screening_service
from app.utils.pagination import PaginationParams
from app.schemas.screening import ScreeningCreate, ScreeningList, ScreeningRead
from app.services.screening import ScreeningService

router = APIRouter(prefix="/screenings", tags=["Screenings"])


@router.post("", response_model=ScreeningRead, status_code=status.HTTP_201_CREATED)
async def create_screening(
    screening_in: ScreeningCreate,
    screening_service: Annotated[ScreeningService, Depends(get_screening_service)],
) -> ScreeningRead:
    """Run a new batch screening."""
    screening = await screening_service.run_screening(screening_in)
    return ScreeningRead.model_validate(screening)


@router.get("", response_model=ScreeningList)
async def list_screenings(
    screening_service: Annotated[ScreeningService, Depends(get_screening_service)],
    pagination: Annotated[PaginationParams, Depends()],
) -> ScreeningList:
    """Retrieve a paginated list of screenings."""
    screenings, total = await screening_service.get_screenings(
        offset=pagination.offset, limit=pagination.size
    )
    return ScreeningList.create(
        items=[ScreeningRead.model_validate(s) for s in screenings],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{screening_id}", response_model=ScreeningRead)
async def get_screening(
    screening_id: uuid.UUID,
    screening_service: Annotated[ScreeningService, Depends(get_screening_service)],
) -> ScreeningRead:
    """Retrieve a screening by ID."""
    screening = await screening_service.get_screening(screening_id)
    return ScreeningRead.model_validate(screening)
