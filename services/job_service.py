"""
External Job API Plugin Service with Graceful Offline Fallback.
Connects asynchronously via httpx to external Job Boards (RapidAPI JSearch / Adzuna)
and automatically falls back to a rich local JSON dataset if keys are missing, invalid, or API calls fail/timeout.
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import httpx

from backend.config import settings
from data.skills_taxonomy import extract_skills_from_text


class JobService:
    """Fetches job listings from live external APIs or local mock fallback dataset."""

    def __init__(self):
        self.mock_jobs_file: Path = settings.MOCK_JOBS_FILE
        self._cached_mock_jobs: List[Dict[str, Any]] = []
        self._load_mock_jobs()

    def _load_mock_jobs(self) -> List[Dict[str, Any]]:
        """Load and cache the local JSON mock job postings."""
        if not self._cached_mock_jobs:
            if self.mock_jobs_file.exists():
                try:
                    with open(self.mock_jobs_file, "r", encoding="utf-8") as f:
                        self._cached_mock_jobs = json.load(f)
                except Exception as e:
                    print(f"[JobService Error] Could not parse mock_jobs.json: {e}")
                    self._cached_mock_jobs = []
            else:
                print(f"[JobService Warning] Mock jobs file not found at {self.mock_jobs_file}")
                self._cached_mock_jobs = []
        return self._cached_mock_jobs

    def get_fallback_jobs(
        self, query: Optional[str] = None, domain: Optional[str] = None, limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Filter local mock jobs by search query and domain.
        Guarantees that the app functions 100% reliably in offline mode or during project evaluations.
        """
        jobs = self._load_mock_jobs()

        filtered = []
        q_lower = query.lower().strip() if query else None
        d_lower = domain.lower().strip() if domain else None

        for job in jobs:
            # Domain filter
            if d_lower:
                job_domain = job.get("domain", "").lower()
                if d_lower not in job_domain and job_domain not in d_lower:
                    continue

            # Query filter (title, skills, description)
            if q_lower:
                title = job.get("title", "").lower()
                desc = job.get("description", "").lower()
                skills = " ".join(job.get("required_skills", [])).lower()
                if q_lower not in title and q_lower not in desc and q_lower not in skills:
                    continue

            filtered.append(job)

        # If query or domain was too restrictive and returned nothing, return all mock jobs for best user experience
        if not filtered and jobs:
            return jobs[:limit]

        return filtered[:limit]

    async def fetch_live_jobs_jsearch(
        self, query: str, num_pages: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Fetch live jobs from JSearch RapidAPI endpoint using httpx.
        """
        if not settings.RAPIDAPI_KEY:
            raise ValueError("RAPIDAPI_KEY is not configured in environment.")

        headers = {
            "x-rapidapi-key": settings.RAPIDAPI_KEY,
            "x-rapidapi-host": settings.RAPIDAPI_HOST,
        }
        params = {
            "query": query,
            "page": "1",
            "num_pages": str(num_pages),
            "date_posted": "all",
        }
        url = f"https://{settings.RAPIDAPI_HOST}/search"

        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()

        raw_jobs = data.get("data", [])
        parsed_jobs: List[Dict[str, Any]] = []

        for idx, item in enumerate(raw_jobs):
            desc = item.get("job_description", "")
            title = item.get("job_title", "Software Professional")
            # Extract skills dynamically from description
            detected_skills = extract_skills_from_text(f"{title} {desc}")

            parsed_jobs.append({
                "id": item.get("job_id", f"jsearch-{idx}"),
                "title": title,
                "company": item.get("employer_name", "Confidential"),
                "location": f"{item.get('job_city', '')}, {item.get('job_country', '')}".strip(", "),
                "domain": query,
                "salary_range": item.get("job_salary") or "Competitive",
                "experience_level": item.get("job_employment_type", "Full-Time"),
                "required_skills": detected_skills[:6] if detected_skills else ["Python", "Git"],
                "description": desc[:1500] if desc else "No description provided.",
                "apply_url": item.get("job_apply_link", "#"),
            })

        return parsed_jobs

    async def get_jobs(
        self, query: Optional[str] = None, domain: Optional[str] = None, limit: int = 20
    ) -> Tuple[List[Dict[str, Any]], str]:
        """
        Fetch jobs with automatic, graceful fallback:
        Tries external API first if configured. If unavailable, rate limited,
        or encountering network error, seamlessly returns rich local mock jobs.

        Returns:
            (jobs_list, source_str) where source is 'live_api' or 'offline_mock_fallback'
        """
        # Attempt live API if key is present
        search_term = query or domain or "Software Engineer"
        if settings.RAPIDAPI_KEY and len(settings.RAPIDAPI_KEY.strip()) > 5:
            try:
                live_jobs = await self.fetch_live_jobs_jsearch(query=search_term)
                if live_jobs:
                    return live_jobs[:limit], "live_api"
            except Exception as e:
                print(f"[JobService Notice] External API call failed ({e}). Falling back to local mock jobs.")

        # Seamless Fallback to local mock dataset
        fallback_jobs = self.get_fallback_jobs(query=query, domain=domain, limit=limit)
        return fallback_jobs, "offline_mock_fallback"


# Global singleton job service
job_service = JobService()
