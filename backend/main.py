"""
FastAPI REST Application for AI Resume Classifier & Smart Job Recommender.
Provides production-ready endpoints with Swagger UI at /docs, CORS,
unified analysis pipeline, entity parsing, and graceful error responses.
"""

from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, Query, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import settings
from backend.schemas import (
    AnalysisResponse,
    HealthResponse,
    ResumeEntities,
    ClassificationResult,
    JobMatchRecommendation,
)
from services.parser import ResumeParser, ResumeParsingError
from services.classifier import classifier
from services.matcher import matcher, get_embedding_model
from services.job_service import job_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warm up models and mock data at application startup."""
    print(f"[{settings.APP_NAME}] Starting up backend on {settings.BACKEND_HOST}:{settings.BACKEND_PORT}...")
    try:
        # Pre-load embedding model in background or warmup
        get_embedding_model()
    except Exception as e:
        print(f"Model pre-warm warning: {e}")
    yield
    print(f"[{settings.APP_NAME}] Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    description="Production-grade AI pipeline for Resume entity parsing, domain classification, and semantic job recommendation.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Enable CORS for Streamlit and web frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ResumeParsingError)
async def resume_parsing_exception_handler(request, exc: ResumeParsingError):
    """Return clean JSON error response instead of 500 crashes."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error_type": "ResumeParsingError",
            "message": exc.message,
            "detail": "Failed to parse document. Please ensure file is an uncorrupted, unencrypted PDF or DOCX."
        },
    )


# ------------------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------------------

@app.get("/api/v1/health", response_model=HealthResponse, tags=["System Health"])
async def health_check():
    """Health check endpoint to verify service and model availability."""
    mock_jobs = job_service.get_fallback_jobs(limit=100)
    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        environment=settings.APP_ENV,
        embedding_model=settings.EMBEDDING_MODEL_NAME,
        model_loaded=matcher.is_transformer_loaded(),
        mock_jobs_available=len(mock_jobs),
    )


@app.post("/api/v1/analyze-resume", response_model=AnalysisResponse, tags=["Core Pipeline"])
async def analyze_resume(
    file: UploadFile = File(..., description="PDF or DOCX resume document"),
    target_domain: Optional[str] = Query(None, description="Optional domain filter override"),
    top_k: int = Query(8, ge=1, le=25, description="Number of top job recommendations to return"),
):
    """
    End-to-end resume intelligence pipeline:
    1. Extracts raw text and entities (Name, Email, Phone, Exp, Skills, Edu) from PDF/DOCX.
    2. Classifies primary domain with confidence scoring.
    3. Fetches job market listings (Live API with graceful fallback to rich mock data).
    4. Computes semantic embeddings (Sentence-Transformers) + skills overlap.
    5. Returns Explainable AI (XAI) insights: matched skills (green) and missing critical skills (red).
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is missing from upload."
        )

    # 1. Ingest file bytes securely
    contents = await file.read()
    if not contents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty (0 bytes)."
        )

    # 2. Parse text and entities
    raw_text = ResumeParser.parse_file(file.filename, contents)
    entities_dict = ResumeParser.parse_entities(raw_text)
    entities = ResumeEntities(**entities_dict)

    # 3. Domain Classification
    pred_domain, confidence, distribution = classifier.classify(raw_text, entities.skills)
    classification = ClassificationResult(
        primary_domain=pred_domain,
        confidence_score=confidence,
        domain_distribution=distribution,
    )

    # 4. Fetch jobs (External API or Mock Fallback)
    eval_domain = target_domain or pred_domain
    jobs, source = await job_service.get_jobs(query=eval_domain, domain=eval_domain, limit=25)

    # 5. Hybrid Semantic & Skill Matching with XAI insights
    recommendations = matcher.match_jobs(
        resume_text=raw_text,
        candidate_skills=entities.skills,
        jobs=jobs,
        target_domain=eval_domain,
        top_k=top_k,
    )

    return AnalysisResponse(
        success=True,
        filename=file.filename,
        entities=entities,
        classification=classification,
        job_recommendations=recommendations,
        total_jobs_evaluated=len(jobs),
        data_source=source,
    )


@app.post("/api/v1/parse-resume", response_model=ResumeEntities, tags=["Entity Extraction"])
async def parse_resume_only(
    file: UploadFile = File(..., description="PDF or DOCX resume document"),
):
    """Extract raw text and structured entities without running the matching engine."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename missing.")

    contents = await file.read()
    raw_text = ResumeParser.parse_file(file.filename, contents)
    entities_dict = ResumeParser.parse_entities(raw_text)
    return ResumeEntities(**entities_dict)


@app.get("/api/v1/jobs", tags=["Job Listings"])
async def list_jobs(
    query: Optional[str] = Query(None, description="Search keyword in title or description"),
    domain: Optional[str] = Query(None, description="Filter by professional domain"),
    limit: int = Query(15, ge=1, le=50),
):
    """List available job postings from live API or local fallback."""
    jobs, source = await job_service.get_jobs(query=query, domain=domain, limit=limit)
    return {
        "success": True,
        "count": len(jobs),
        "source": source,
        "jobs": jobs,
    }
