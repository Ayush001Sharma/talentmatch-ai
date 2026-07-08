"""
Candidate upload API tests.
"""
import uuid
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_upload_candidate(client: AsyncClient):
    # Dummy PDF content
    pdf_content = b"%PDF-1.4\nTest Resume\n"
    
    files = {"file": ("resume.pdf", pdf_content, "application/pdf")}
    
    response = await client.post("/api/v1/candidates/upload", files=files)
    assert response.status_code == 201
    
    data = response.json()
    assert data["full_name"] == "Test User"
    assert data["email"] == "test@example.com"
    
    candidate_id = data["id"]
    
    # Get candidate
    response = await client.get(f"/api/v1/candidates/{candidate_id}")
    assert response.status_code == 200
    assert response.json()["id"] == candidate_id

@pytest.mark.asyncio
async def test_bulk_upload_candidates(client: AsyncClient):
    pdf_content = b"%PDF-1.4\nTest Resume\n"
    
    files = [
        ("files", ("resume1.pdf", pdf_content, "application/pdf")),
        ("files", ("resume2.pdf", pdf_content, "application/pdf"))
    ]
    
    response = await client.post("/api/v1/candidates/bulk-upload", files=files)
    assert response.status_code == 201
    
    data = response.json()
    assert data["total_uploaded"] == 2
    assert data["total_succeeded"] == 1
    assert data["total_failed"] == 1
    assert len(data["succeeded"]) == 1
