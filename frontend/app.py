"""
AI Resume Classifier & Smart Job Recommender Dashboard.
Interactive Streamlit Frontend with modern visual aesthetics,
real-time multi-part document parsing, domain classification metrics,
and Explainable AI (XAI) skill-gap recommendations.
"""

import os
import sys
import json
from pathlib import Path
import streamlit as st
import httpx

# Ensure project root is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.config import settings
from data.skills_taxonomy import DOMAINS
from services.parser import ResumeParser, ResumeParsingError
from services.classifier import classifier
from services.matcher import matcher
from services.job_service import job_service

# ------------------------------------------------------------------------------
# Page Configuration & Styling
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Resume Classifier & Job Recommender",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Aesthetic CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Outfit:wght@500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    h1, h2, h3, h4 {
        font-family: 'Outfit', sans-serif;
        letter-spacing: -0.02em;
    }

    .main-title {
        background: linear-gradient(135deg, #2563eb 0%, #7c3aed 50%, #db2777 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.3rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }

    .sub-title {
        color: #64748b;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }

    .stat-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(226, 232, 240, 0.15);
        border-radius: 14px;
        padding: 1.2rem;
        box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px -4px rgba(0, 0, 0, 0.1);
    }

    .skill-badge-matched {
        display: inline-block;
        background: #059669;
        color: #ffffff;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 9999px;
        margin: 3px 4px 3px 0;
        font-size: 0.82rem;
        box-shadow: 0 1px 3px rgba(5, 150, 105, 0.3);
    }

    .skill-badge-missing {
        display: inline-block;
        background: #dc2626;
        color: #ffffff;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 9999px;
        margin: 3px 4px 3px 0;
        font-size: 0.82rem;
        box-shadow: 0 1px 3px rgba(220, 38, 38, 0.3);
    }

    .skill-badge-candidate {
        display: inline-block;
        background: #4f46e5;
        color: #ffffff;
        font-weight: 500;
        padding: 4px 11px;
        border-radius: 9999px;
        margin: 3px 4px 3px 0;
        font-size: 0.82rem;
    }

    .job-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.2rem;
        transition: all 0.2s ease;
    }
    .job-card:hover {
        border-color: #6366f1;
        box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.15);
    }

    .match-pill-excellent {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 6px 14px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 0.95rem;
    }
    .match-pill-strong {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        padding: 6px 14px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 0.95rem;
    }
    .match-pill-moderate {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        padding: 6px 14px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 0.95rem;
    }
    .match-pill-low {
        background: linear-gradient(135deg, #ef4444 0%, #b91c1c 100%);
        color: white;
        padding: 6px 14px;
        border-radius: 9999px;
        font-weight: 700;
        font-size: 0.95rem;
    }

    .status-online {
        color: #10b981;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .status-offline {
        color: #f59e0b;
        font-weight: 600;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# Sample Demo Resumes
# ------------------------------------------------------------------------------
SAMPLE_RESUMES = {
    "Data Scientist & AI Specialist": {
        "filename": "sample_data_scientist.txt",
        "text": """Alex Morgan
alex.morgan@datascience.io | (415) 890-1234 | San Francisco, CA | linkedin.com/in/alexmorgan-ai

PROFESSIONAL SUMMARY
Senior Data Scientist with 5+ years of experience specializing in deep learning, natural language processing, and scalable machine learning systems. Proven expertise in building RAG architectures with Sentence-Transformers and fine-tuning open-source LLMs.

TECHNICAL SKILLS
Languages & Frameworks: Python, SQL, R, PyTorch, Scikit-Learn, Pandas, NumPy, Hugging Face, Transformers, Sentence-Transformers, LangChain
ML & Vector Tools: Vector Databases, ChromaDB, Pinecone, FAISS, MLflow, Docker, Airflow
Data Engineering: BigQuery, Snowflake, Apache Spark, Data Visualization, Tableau, Matplotlib

PROFESSIONAL EXPERIENCE
Senior AI Engineer | Cognitive AI Labs (2022 - Present)
- Engineered enterprise semantic search pipelines with Sentence-Transformers ('all-MiniLM-L6-v2') and ChromaDB, reducing search retrieval latency by 45%.
- Fine-tuned transformer models with PyTorch and Hugging Face for automated document classification and named entity extraction.
- Orchestrated automated model tracking and deployment pipelines with MLflow and Docker on AWS.

Machine Learning Engineer | DataOrbit Analytics (2019 - 2022)
- Built predictive customer retention models with Scikit-Learn and XGBoost achieving 91% ROC-AUC score.
- Designed automated ETL feature extraction pipelines in Pandas and SQL processing 10M+ daily events.

EDUCATION
Master of Science in Computer Science | Stanford University (2019)
Bachelor of Science in Data Science | UC Berkeley (2017)
"""
    },
    "Cloud & DevOps Engineer": {
        "filename": "sample_devops_engineer.txt",
        "text": """Sarah Jenkins
sarah.jenkins@cloudops.net | (206) 555-8791 | Seattle, WA | github.com/sjenk-ops

PROFESSIONAL SUMMARY
Results-driven Cloud & DevOps Engineer with 6+ years of experience automating scalable cloud infrastructures, Kubernetes clusters, and zero-downtime CI/CD deployment pipelines on AWS.

TECHNICAL SKILLS
Cloud & Infrastructure: AWS, Microsoft Azure, Google Cloud Platform, Docker, Kubernetes, Helm, Terraform, Ansible
CI/CD & Monitoring: GitHub Actions, Jenkins, CI/CD, GitLab CI, Prometheus, Grafana, Datadog, ELK Stack
Systems & Networking: Linux, Bash, Shell Scripting, Nginx, Networking, TCP/IP, VPC, Site Reliability Engineering

PROFESSIONAL EXPERIENCE
Lead DevOps & SRE Engineer | CloudForge Systems (2021 - Present)
- Architected multi-region AWS infrastructure using Terraform and Kubernetes (EKS), supporting 99.99% availability.
- Automated end-to-end CI/CD release cycles with GitHub Actions and Docker, reducing deployment cycle time from 2 hours to 8 minutes.
- Configured real-time system observability and alerting using Prometheus, Grafana, and Datadog.

Cloud Operations Engineer | Apex Networks (2018 - 2021)
- Managed production Linux servers and microservice routing via Nginx reverse proxies.
- Built automated backup and disaster recovery runbooks using Bash and Ansible.

EDUCATION
Bachelor of Science in Information Technology | University of Washington (2018)
"""
    },
    "Senior Full-Stack Engineer": {
        "filename": "sample_fullstack_dev.txt",
        "text": """David Chen
david.chen@fullstack.dev | (512) 443-9821 | Austin, TX | github.com/dchen-dev

PROFESSIONAL SUMMARY
Versatile Senior Full-Stack Software Engineer with 7+ years of experience engineering high-performance web applications using Python (FastAPI/Django) and modern TypeScript/React.

TECHNICAL SKILLS
Languages: Python, TypeScript, JavaScript, SQL, HTML5, CSS3
Backend & APIs: FastAPI, Django, Node.js, Express.js, RESTful APIs, GraphQL, Microservices
Databases & Storage: PostgreSQL, Redis, MongoDB, MySQL
Frontend & DevOps: React, Next.js, Tailwind CSS, Docker, Git, GitHub, PyTest, Jest

PROFESSIONAL EXPERIENCE
Senior Full-Stack Engineer | Nexus Distributed Systems (2020 - Present)
- Designed and maintained asynchronous REST APIs in FastAPI and PostgreSQL handling 50k requests/min.
- Developed intuitive frontend client interfaces in React, TypeScript, and Tailwind CSS.
- Implemented caching layers in Redis and containerized microservices using Docker.

Software Engineer | Voxel Interactive (2017 - 2020)
- Developed responsive web applications in JavaScript, React, and Django.
- Collaborated in Agile/Scrum sprints, conducting code reviews and maintaining unit tests with Jest and PyTest.

EDUCATION
Bachelor of Science in Computer Science | University of Texas at Austin (2017)
"""
    }
}


# ------------------------------------------------------------------------------
# Backend Communication & Fallback Helpers
# ------------------------------------------------------------------------------
def check_backend_health() -> dict:
    """Check if the FastAPI backend service is running locally."""
    api_url = f"http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}/api/v1/health"
    try:
        with httpx.Client(timeout=1.5) as client:
            resp = client.get(api_url)
            if resp.status_code == 200:
                return {"online": True, "data": resp.json()}
    except Exception:
        pass
    return {"online": False, "data": None}


def run_pipeline(filename: str, file_bytes: bytes, target_domain: str = None, top_k: int = 10) -> dict:
    """
    Run resume analysis pipeline.
    Attempts FastAPI endpoint first; falls back to embedded services if FastAPI is not active.
    """
    api_url = f"http://{settings.BACKEND_HOST}:{settings.BACKEND_PORT}/api/v1/analyze-resume"
    params = {"top_k": top_k}
    if target_domain and target_domain != "All Domains":
        params["target_domain"] = target_domain

    # Attempt FastAPI call
    try:
        files = {"file": (filename, file_bytes, "application/octet-stream")}
        with httpx.Client(timeout=15.0) as client:
            response = client.post(api_url, params=params, files=files)
            if response.status_code == 200:
                data = response.json()
                data["executed_via"] = "FastAPI Backend (/api/v1/analyze-resume)"
                return data
    except Exception:
        pass

    # Embedded in-process execution fallback
    raw_text = ResumeParser.parse_file(filename, file_bytes)
    entities_dict = ResumeParser.parse_entities(raw_text)
    pred_domain, confidence, distribution = classifier.classify(raw_text, entities_dict["skills"])

    eval_domain = target_domain if (target_domain and target_domain != "All Domains") else pred_domain
    jobs, source = job_service.get_fallback_jobs(query=eval_domain, domain=eval_domain, limit=25), "offline_mock_fallback"

    recommendations = matcher.match_jobs(
        resume_text=raw_text,
        candidate_skills=entities_dict["skills"],
        jobs=jobs,
        target_domain=eval_domain,
        top_k=top_k
    )

    return {
        "success": True,
        "filename": filename,
        "entities": entities_dict,
        "classification": {
            "primary_domain": pred_domain,
            "confidence_score": confidence,
            "domain_distribution": distribution
        },
        "job_recommendations": [r.dict() if hasattr(r, "dict") else r.__dict__ for r in recommendations],
        "total_jobs_evaluated": len(jobs),
        "data_source": source,
        "executed_via": "Embedded Local Pipeline (FastAPI Offline Fallback)"
    }


# ------------------------------------------------------------------------------
# Sidebar Controls
# ------------------------------------------------------------------------------
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=400&auto=format&fit=crop&q=80", use_column_width=True)
    st.markdown("### ⚙️ Pipeline Controls")

    # Backend Status Indicator
    health = check_backend_health()
    if health["online"]:
        st.markdown(f'<span class="status-online">🟢 FastAPI Backend: Online</span> (Port {settings.BACKEND_PORT})', unsafe_allow_html=True)
    else:
        st.markdown(f'<span class="status-offline">🟡 FastAPI Backend: Offline</span> (Embedded Fallback Active)', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### 📂 1. Upload or Select Resume")

    uploaded_file = st.file_uploader(
        "Upload Candidate Resume (PDF or DOCX)",
        type=["pdf", "docx", "txt"],
        help="Upload multi-part resume files. Encrypted and corrupted files are handled safely."
    )

    st.markdown("##### 🚀 Quick Demo Resumes (1-Click)")
    demo_choice = st.radio(
        "Load pre-packaged profiles:",
        ["None (Upload Your Own)"] + list(SAMPLE_RESUMES.keys()),
        index=1  # Default to Data Scientist for instant wow effect
    )

    st.markdown("---")
    st.markdown("#### 🎯 2. Match Configuration")

    domain_filter = st.selectbox(
        "Filter by Target Domain:",
        ["All Domains"] + DOMAINS,
        index=0
    )

    min_score_threshold = st.slider(
        "Minimum Match Score Threshold (%)",
        min_value=30,
        max_value=95,
        value=50,
        step=5
    )

    top_k_results = st.slider(
        "Max Job Recommendations",
        min_value=3,
        max_value=15,
        value=6,
        step=1
    )

    st.markdown("---")
    st.markdown(
        "<small style='color: #94a3b8;'>Model: <b>all-MiniLM-L6-v2</b><br>"
        "Fallback: <b>Offline Mock Data (24 Jobs)</b><br>"
        "AI Engine: <b>Sentence-Transformers + Scikit-Learn</b></small>",
        unsafe_allow_html=True
    )


# ------------------------------------------------------------------------------
# Main Header
# ------------------------------------------------------------------------------
st.markdown('<div class="main-title">🎯 AI Resume Classifier & Smart Job Recommender</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Semantic Profile Matching • Explainable AI (XAI) Skill-Gap Analysis • Multi-Format Resume Ingestion</div>',
    unsafe_allow_html=True
)

# ------------------------------------------------------------------------------
# Process Active Resume
# ------------------------------------------------------------------------------
active_filename = None
active_bytes = None

if uploaded_file is not None:
    active_filename = uploaded_file.name
    active_bytes = uploaded_file.read()
elif demo_choice != "None (Upload Your Own)":
    demo_info = SAMPLE_RESUMES[demo_choice]
    active_filename = demo_info["filename"]
    active_bytes = demo_info["text"].encode("utf-8")

if not active_bytes:
    st.info("👈 Please upload a candidate resume (.pdf or .docx) or select one of the Quick Demo Resumes in the sidebar to begin.")
    st.stop()

# Run Pipeline
with st.spinner("Analyzing resume semantics, predicting domain, and matching job listings..."):
    try:
        result = run_pipeline(
            filename=active_filename,
            file_bytes=active_bytes,
            target_domain=domain_filter,
            top_k=top_k_results
        )
    except ResumeParsingError as e:
        st.error(f"⚠️ Document Parsing Error: {e.message}")
        st.stop()
    except Exception as e:
        st.error(f"⚠️ Error executing intelligence pipeline: {str(e)}")
        st.stop()

entities = result["entities"]
classification = result["classification"]
recommendations = result["job_recommendations"]

# ------------------------------------------------------------------------------
# Candidate Overview & AI Domain Classification (Top Dashboard)
# ------------------------------------------------------------------------------
col_profile, col_ai = st.columns([1.1, 0.9])

with col_profile:
    st.markdown("### 👤 Candidate Profile")
    with st.container():
        st.markdown(f"""
        <div class="stat-card">
            <h3 style="margin-top:0; color:#3b82f6;">{entities.get('name') or 'Candidate Profile'}</h3>
            <p style="margin-bottom:6px;"><b>📧 Email:</b> {entities.get('email') or 'Not specified'}</p>
            <p style="margin-bottom:6px;"><b>📱 Phone:</b> {entities.get('phone') or 'Not specified'}</p>
            <p style="margin-bottom:6px;"><b>⏳ Experience:</b> ~{entities.get('years_of_experience', 0)} years</p>
            <p style="margin-bottom:6px;"><b>🎓 Education:</b> {', '.join(entities.get('education', []))}</p>
            <p style="margin-bottom:2px; font-weight:600;">🛠️ Detected Skills ({len(entities.get('skills', []))}):</p>
            <div style="margin-top:4px;">
                {' '.join(f'<span class="skill-badge-candidate">{s}</span>' for s in entities.get('skills', []))}
            </div>
        </div>
        """, unsafe_allow_html=True)

with col_ai:
    st.markdown("### 🤖 AI Domain Classification")
    pred_domain = classification["primary_domain"]
    confidence = classification["confidence_score"]
    
    st.markdown(f"""
    <div class="stat-card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <span style="color:#64748b; font-size:0.9rem; font-weight:600;">PRIMARY PREDICTED DOMAIN</span>
                <h3 style="margin: 4px 0 0 0; color:#8b5cf6;">{pred_domain}</h3>
            </div>
            <div style="text-align:right;">
                <span style="font-size:1.8rem; font-weight:800; color:#10b981;">{confidence}%</span><br>
                <small style="color:#64748b;">Confidence</small>
            </div>
        </div>
        <div style="margin-top:12px;">
            <div style="background:#e2e8f0; border-radius:9999px; height:8px; overflow:hidden;">
                <div style="background:linear-gradient(90deg, #8b5cf6, #10b981); width:{min(100, confidence)}%; height:100%;"></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("##### Domain Affinity Distribution")
    dist = classification.get("domain_distribution", {})
    for dom, score in sorted(dist.items(), key=lambda x: x[1], reverse=True)[:4]:
        c1, c2 = st.columns([3, 1])
        c1.progress(min(1.0, score / 100.0), text=dom)
        c2.markdown(f"**{score}%**")

st.markdown("---")

# ------------------------------------------------------------------------------
# Recommendation Analytics Metric Bar
# ------------------------------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
filtered_recs = [r for r in recommendations if r.get("overall_match_score", 0) >= min_score_threshold]
top_score = max([r.get("overall_match_score", 0) for r in filtered_recs], default=0.0)

with m1:
    st.metric("Total Jobs Evaluated", result.get("total_jobs_evaluated", 0))
with m2:
    st.metric("Eligible Matches", len(filtered_recs))
with m3:
    st.metric("Top Match Score", f"{top_score}%")
with m4:
    source_label = "Live API" if result.get("data_source") == "live_api" else "Local Mock Dataset"
    st.metric("Market Data Source", source_label)

st.markdown("### 💼 Ranked Job Recommendations & Skill-Gap Insights")
st.caption(f"Evaluated with hybrid weighting: 60% Semantic Relevance (Sentence-Transformers) + 40% Required Skills Match Ratio.")

if not filtered_recs:
    st.warning(f"No jobs matched the minimum score threshold of {min_score_threshold}%. Try lowering the threshold in the sidebar.")
else:
    for idx, job in enumerate(filtered_recs):
        score = job.get("overall_match_score", 0)
        sem_score = job.get("semantic_score", 0)
        skl_score = job.get("skill_score", 0)
        xai = job.get("xai_insights", {})
        matched_skills = xai.get("matched_skills", [])
        missing_skills = xai.get("missing_critical_skills", [])

        # Match tier styling
        if score >= 80:
            pill_class = "match-pill-excellent"
            tier_text = "EXCELLENT MATCH"
        elif score >= 65:
            pill_class = "match-pill-strong"
            tier_text = "STRONG MATCH"
        elif score >= 50:
            pill_class = "match-pill-moderate"
            tier_text = "MODERATE MATCH"
        else:
            pill_class = "match-pill-low"
            tier_text = "DEVELOPING MATCH"

        with st.container():
            st.markdown(f"""
            <div class="job-card">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap;">
                    <div>
                        <h4 style="margin:0 0 4px 0; color:#1e293b; font-size:1.25rem;">{job.get('title')}</h4>
                        <div style="color:#64748b; font-size:0.95rem; margin-bottom:8px;">
                            🏢 <b>{job.get('company')}</b> • 📍 {job.get('location')} • 💼 {job.get('domain')} • 💰 {job.get('salary_range')}
                        </div>
                    </div>
                    <div>
                        <span class="{pill_class}">{score}% MATCH</span>
                    </div>
                </div>
                
                <div style="margin: 10px 0; font-size: 0.88rem; color: #475569;">
                    <b>Breakdown:</b> Semantic Relevance: <code>{sem_score}%</code> | Skill Match Ratio: <code>{skl_score}%</code> | Level: <code>{job.get('experience_level')}</code>
                </div>

                <div style="margin-top: 10px;">
                    <span style="font-size:0.85rem; font-weight:700; color:#059669;">🟢 MATCHED SKILLS ({len(matched_skills)}):</span><br>
                    {' '.join(f'<span class="skill-badge-matched">✓ {s}</span>' for s in matched_skills) if matched_skills else '<span style="color:#94a3b8; font-size:0.85rem;">None explicitly detected</span>'}
                </div>

                <div style="margin-top: 8px;">
                    <span style="font-size:0.85rem; font-weight:700; color:#dc2626;">🔴 MISSING CRITICAL SKILLS ({len(missing_skills)}):</span><br>
                    {' '.join(f'<span class="skill-badge-missing">✕ {s}</span>' for s in missing_skills) if missing_skills else '<span style="color:#059669; font-size:0.85rem;">All required skills present!</span>'}
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"📖 View Description & Application Details for '{job.get('title')}'"):
                st.write(job.get("description"))
                apply_url = job.get("apply_url")
                if apply_url and apply_url != "#":
                    st.link_button("🌐 Apply on Company Portal", apply_url)
                else:
                    st.button("🌐 Apply on Company Portal", key=f"apply_{job.get('job_id')}_{idx}", disabled=True)

# ------------------------------------------------------------------------------
# System Execution Footer
# ------------------------------------------------------------------------------
st.markdown("---")
st.caption(f"⚡ Pipeline Executed Via: `{result.get('executed_via')}` | Active Model: `SentenceTransformers(all-MiniLM-L6-v2)` | Offline Fallback Protection: `ACTIVE`")
