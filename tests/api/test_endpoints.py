"""
API endpoint tests covering CRUD operations and error handling.
"""
import uuid
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

@pytest.mark.asyncio
async def test_jobs_crud(client: AsyncClient):
    # 1. Create a job
    job_in = {
        "title": "Backend Engineer",
        "description": "Develop and maintain backend services in Python and FastAPI.",
        "required_skills": ["python", "fastapi", "sql"],
        "min_experience_years": 3.0,
        "status": "active"
    }
    
    # Needs to mock AI Embedding Engine for job creation
    response = await client.post("/api/v1/jobs", json=job_in)
    assert response.status_code == 201
    
    data = response.json()
    assert data["title"] == "Backend Engineer"
    assert data["required_skills"] == ["python", "fastapi", "sql"]
    job_id = data["id"]
    
    # 2. Get the job
    response = await client.get(f"/api/v1/jobs/{job_id}")
    assert response.status_code == 200
    assert response.json()["id"] == job_id
    
    # 3. Update the job
    job_up = {"title": "Senior Backend Engineer"}
    response = await client.patch(f"/api/v1/jobs/{job_id}", json=job_up)
    assert response.status_code == 200
    assert response.json()["title"] == "Senior Backend Engineer"
    
    # 4. List jobs
    response = await client.get("/api/v1/jobs")
    assert response.status_code == 200
    list_data = response.json()
    assert list_data["total"] >= 1
    assert any(j["id"] == job_id for j in list_data["items"])
    
    # 5. Delete the job
    response = await client.delete(f"/api/v1/jobs/{job_id}")
    assert response.status_code == 204
    
    # 6. Verify deletion
    response = await client.get(f"/api/v1/jobs/{job_id}")
    assert response.status_code == 404
