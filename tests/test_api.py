"""
Integration tests for FastAPI endpoints using TestClient.
"""

from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)
SAMPLES_DIR = Path(__file__).resolve().parent.parent / "sample_resumes"


def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["mock_jobs_available"] >= 20


def test_analyze_resume_endpoint_success():
    pdf_path = SAMPLES_DIR / "sample_data_scientist.pdf"
    assert pdf_path.exists()

    with open(pdf_path, "rb") as f:
        response = client.post(
            "/api/v1/analyze-resume",
            files={"file": ("sample_data_scientist.pdf", f, "application/pdf")},
            params={"top_k": 5}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["entities"]["name"] == "Marcus Sterling"
    assert "Python" in data["entities"]["skills"]
    assert data["classification"]["primary_domain"] == "Data Science & AI"
    assert len(data["job_recommendations"]) <= 5
    assert len(data["job_recommendations"]) > 0

    top_rec = data["job_recommendations"][0]
    assert "overall_match_score" in top_rec
    assert "xai_insights" in top_rec
    assert "matched_skills" in top_rec["xai_insights"]
    assert "missing_critical_skills" in top_rec["xai_insights"]


def test_analyze_resume_corrupted_pdf_graceful_error():
    corrupted_path = SAMPLES_DIR / "corrupted_sample.pdf"
    with open(corrupted_path, "rb") as f:
        response = client.post(
            "/api/v1/analyze-resume",
            files={"file": ("corrupted_sample.pdf", f, "application/pdf")}
        )

    assert response.status_code == 422
    data = response.json()
    assert data["success"] is False
    assert data["error_type"] == "ResumeParsingError"
    assert "corrupted" in data["message"].lower() or "not extract" in data["message"].lower() or "invalid" in data["message"].lower()


def test_list_jobs_endpoint():
    response = client.get("/api/v1/jobs?domain=Cloud%20%26%20DevOps&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["jobs"]) > 0
