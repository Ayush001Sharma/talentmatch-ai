"""
Screening and export API tests.
"""
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_screening_flow(client: AsyncClient):
    # 1. Create a job
    job_resp = await client.post("/api/v1/jobs", json={
        "title": "Software Engineer",
        "description": "Python Developer",
        "required_skills": ["python"],
        "min_experience_years": 2.0,
        "status": "active"
    })
    job_id = job_resp.json()["id"]

    # 2. Upload a candidate
    pdf_content = b"%PDF-1.4\nTest Resume\n"
    cand_resp = await client.post(
        "/api/v1/candidates/upload", 
        files={"file": ("resume.pdf", pdf_content, "application/pdf")}
    )
    cand_id = cand_resp.json()["id"]

    # 3. Create a screening
    scr_resp = await client.post("/api/v1/screenings", json={
        "job_id": job_id,
        "candidate_ids": [cand_id],
        "name": "Initial Screening"
    })
    assert scr_resp.status_code == 201
    scr_id = scr_resp.json()["id"]

    # 4. Get screening details
    get_scr = await client.get(f"/api/v1/screenings/{scr_id}")
    assert get_scr.status_code == 200
    assert get_scr.json()["total_candidates"] == 1

    # 5. List screening results
    res_resp = await client.get(f"/api/v1/screenings/{scr_id}/results")
    assert res_resp.status_code == 200
    assert res_resp.json()["total"] == 1
    assert res_resp.json()["items"][0]["candidate"]["id"] == cand_id

    # 6. Test exports
    csv_resp = await client.get(f"/api/v1/screenings/{scr_id}/exports?format=csv")
    assert csv_resp.status_code == 200
    assert "attachment; filename=" in csv_resp.headers["content-disposition"]
    
    excel_resp = await client.get(f"/api/v1/screenings/{scr_id}/exports?format=excel")
    assert excel_resp.status_code == 200
