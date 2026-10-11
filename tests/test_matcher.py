"""
Unit tests for AI Classifier, Semantic Matcher, and Explainable AI (XAI) skill gaps.
"""

from services.classifier import classifier
from services.matcher import matcher
from services.job_service import job_service


def test_classifier_data_science():
    text = """
    Alex Morgan
    Experienced Machine Learning Engineer and Data Scientist.
    Proficient in Python, PyTorch, Scikit-Learn, Deep Learning, NLP, Transformers, and Big Data.
    Built predictive models and RAG applications with vector databases.
    """
    skills = ["Python", "PyTorch", "Scikit-Learn", "Deep Learning", "Transformers"]
    primary_domain, conf, dist = classifier.classify(text, skills)
    
    assert primary_domain == "Data Science & AI"
    assert conf > 25.0
    assert "Data Science & AI" in dist


def test_classifier_devops():
    text = """
    Senior DevOps Engineer with extensive expertise in AWS, Kubernetes, Docker, Terraform, CI/CD, and Linux.
    Automated zero-downtime deployments and monitoring with Prometheus and Grafana.
    """
    skills = ["AWS", "Kubernetes", "Docker", "Terraform", "CI/CD", "Prometheus"]
    primary_domain, conf, dist = classifier.classify(text, skills)

    assert primary_domain == "Cloud & DevOps"
    assert conf > 25.0


def test_xai_skill_gap_calculation():
    candidate_skills = ["Python", "FastAPI", "PostgreSQL"]
    job_required_skills = ["Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes"]

    xai = matcher.calculate_xai_skills(candidate_skills, job_required_skills)
    
    # Matched skills (Green)
    assert "Python" in xai.matched_skills
    assert "FastAPI" in xai.matched_skills
    assert "PostgreSQL" in xai.matched_skills
    
    # Missing critical skills (Red)
    assert "Docker" in xai.missing_critical_skills
    assert "Kubernetes" in xai.missing_critical_skills
    assert xai.skill_match_ratio == 0.6  # 3 out of 5


def test_semantic_job_recommendation_ranking():
    resume_text = "Senior Python engineer specializing in FastAPI and scalable web services."
    skills = ["Python", "FastAPI", "PostgreSQL", "Docker"]
    jobs = job_service.get_fallback_jobs(limit=10)

    recommendations = matcher.match_jobs(
        resume_text=resume_text,
        candidate_skills=skills,
        jobs=jobs,
        top_k=5
    )

    assert len(recommendations) > 0
    assert recommendations[0].overall_match_score >= recommendations[-1].overall_match_score
    # Verify XAI insights are populated
    assert recommendations[0].xai_insights is not None
