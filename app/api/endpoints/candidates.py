"""
Candidates API endpoints.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.dependencies import get_candidate_service
from app.schemas.candidate import BulkUploadResponse, CandidateList, CandidateRead, FileType
from app.utils.pagination import PaginationParams
from app.services.candidate import CandidateService

router = APIRouter(prefix="/candidates", tags=["Candidates"])


def _validate_file_extension(filename: str) -> FileType:
    """Extract and validate file extension."""
    if not filename:
        raise HTTPException(status_code=400, detail="Filename missing")
    ext = filename.split(".")[-1].lower()
    if ext not in ["pdf", "docx"]:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    return ext  # type: ignore


@router.post("/upload", response_model=CandidateRead, status_code=status.HTTP_201_CREATED)
async def upload_candidate(
    file: UploadFile = File(...),
    candidate_service: CandidateService = Depends(get_candidate_service),
) -> CandidateRead:
    """Upload and process a single resume."""
    file_type = _validate_file_extension(file.filename or "")
    content = await file.read()
    
    candidate = await candidate_service.process_single_resume(
        filename=file.filename or "resume",
        file_type=file_type,
        content=content,
    )
    return CandidateRead.model_validate(candidate)


@router.post("/bulk-upload", response_model=BulkUploadResponse, status_code=status.HTTP_201_CREATED)
async def bulk_upload_candidates(
    files: list[UploadFile] = File(...),
    candidate_service: CandidateService = Depends(get_candidate_service),
) -> BulkUploadResponse:
    """Upload and process multiple resumes in batch (max 100)."""
    parsed_files = []
    for file in files:
        try:
            file_type = _validate_file_extension(file.filename or "")
            content = await file.read()
            parsed_files.append((file.filename or "resume", file_type, content))
        except HTTPException:
            # Skip invalid files silently or handle via bulk response error array
            pass
            
    response = await candidate_service.process_bulk_resumes(parsed_files)
    return response


@router.get("", response_model=CandidateList)
async def list_candidates(
    candidate_service: Annotated[CandidateService, Depends(get_candidate_service)],
    pagination: Annotated[PaginationParams, Depends()],
) -> CandidateList:
    """Retrieve a paginated list of candidates."""
    candidates, total = await candidate_service.get_candidates(
        offset=pagination.offset, limit=pagination.size
    )
    return CandidateList.create(
        items=[CandidateRead.model_validate(c) for c in candidates],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{candidate_id}", response_model=CandidateRead)
async def get_candidate(
    candidate_id: uuid.UUID,
    candidate_service: Annotated[CandidateService, Depends(get_candidate_service)],
) -> CandidateRead:
    """Retrieve a candidate by ID."""
    candidate = await candidate_service.get_candidate(candidate_id)
    return CandidateRead.model_validate(candidate)
