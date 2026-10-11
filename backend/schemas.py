"""
Pydantic Schemas for Request and Response Payloads.
Enforces strict type validation and documentation for FastAPI endpoints.
"""

from typing import List, Dict, Optional
from pydantic import BaseModel, Field


class ResumeEntities(BaseModel):
    name: Optional[str] = Field(None, description="Extracted candidate name")
    email: Optional[str] = Field(None, description="Extracted candidate email address")
    phone: Optional[str] = Field(None, description="Extracted candidate phone number")
    years_of_experience: float = Field(0.0, description="Estimated total years of professional experience")
    skills: List[str] = Field(default_factory=list, description="List of detected technical skills")
    education: List[str] = Field(default_factory=list, description="Extracted education and degrees")
    raw_text_length: int = Field(0, description="Total characters extracted from resume")
    raw_text_preview: Optional[str] = Field(None, description="First 300 characters preview of resume text")


class ClassificationResult(BaseModel):
    primary_domain: str = Field(..., description="Top predicted professional domain")
    confidence_score: float = Field(..., ge=0.0, le=100.0, description="Confidence percentage for primary domain")
    domain_distribution: Dict[str, float] = Field(
        default_factory=dict, description="Affinity distribution across all domains (percentages)"
    )


class ExplainableSkillGap(BaseModel):
    matched_skills: List[str] = Field(default_factory=list, description="Skills present in both resume and job listing (Green)")
    missing_critical_skills: List[str] = Field(default_factory=list, description="Required skills absent from resume (Red)")
    skill_match_ratio: float = Field(..., ge=0.0, le=1.0, description="Ratio of matched required skills")


class JobMatchRecommendation(BaseModel):
    job_id: str
    title: str
    company: str
    location: str
    domain: str
    salary_range: Optional[str] = "Competitive / Dependent on experience"
    experience_level: Optional[str] = "All Levels"
    description: str
    apply_url: Optional[str] = "#"
    semantic_score: float = Field(..., ge=0.0, le=100.0, description="Semantic cosine similarity percentage")
    skill_score: float = Field(..., ge=0.0, le=100.0, description="Keyword skills overlap percentage")
    overall_match_score: float = Field(..., ge=0.0, le=100.0, description="Composite weighted match percentage")
    xai_insights: ExplainableSkillGap


class AnalysisResponse(BaseModel):
    success: bool = True
    filename: str
    entities: ResumeEntities
    classification: ClassificationResult
    job_recommendations: List[JobMatchRecommendation]
    total_jobs_evaluated: int
    data_source: str = Field("offline_mock_fallback", description="Data source used for jobs ('live_api' or 'offline_mock_fallback')")


class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
    embedding_model: str
    model_loaded: bool
    mock_jobs_available: int
