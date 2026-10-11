# 🎯 AI Resume Classifier & Smart Job Recommender Dashboard

A production-ready full-stack AI web application engineered to parse multi-format resumes (PDF, DOCX), classify candidates into primary professional tech domains using machine learning, and compute hybrid semantic recommendations against live or fallback job markets with **Explainable AI (XAI)** skill-gap analytics.

---

## 🌟 Key Features

1. **Robust Multi-Format Document Ingestion**:
   - Ingests `.pdf`, `.docx`, and text resume uploads.
   - Dual-engine PDF extraction using **PyMuPDF (`pymupdf`)** with fallback to **`pypdf`**.
   - **Bulletproof Error Handling**: Gracefully handles password-protected, encrypted, corrupted, or empty files, returning structured JSON errors (`HTTP 422/400`) instead of server crashes.
   - Heuristic & regex entity extractors for **Candidate Name**, **Email**, **Phone**, **Years of Experience**, **Education**, and **Technical Skills**.

2. **AI Resume Classification Engine**:
   - Classifies candidates across 6 core professional domains:
     - 💻 Software Engineering
     - 🤖 Data Science & AI
     - ☁️ Cloud & DevOps
     - 🎨 UI/UX Design
     - 📊 Product Management
     - 🛡️ Cybersecurity
   - Combines **scikit-learn TF-IDF** domain centroid vectors and domain skill densities to output normalized confidence percentages and full probability distributions.

3. **Hybrid Semantic Matching Engine & Explainable AI (XAI)**:
   - Dense 384-dimensional semantic embeddings using **Sentence-Transformers (`all-MiniLM-L6-v2`)**.
   - Cosine Similarity computation for semantic contextual alignment.
   - Explicit skill match ratio calculation between resume and job requirements.
   - **Weighted Composite Score**:
     $$\text{Overall Match Score (\%)} = (0.60 \times \text{Semantic Score}) + (0.40 \times \text{Skill Match Ratio}) \times 100$$
   - **Explainable AI (XAI) Visual Insights**:
     - 🟢 **Matched Skills (Green)**: Verified competencies shared by candidate and job.
     - 🔴 **Missing Critical Skills (Red)**: Target skills lacking in candidate resume for actionable upskilling.

4. **External Job API Plugin with Graceful Offline Fallback**:
   - Connects asynchronously via **`httpx`** to external Job Board APIs (RapidAPI JSearch / Adzuna pattern) configured securely through `.env`.
   - **Automatic Fallback Guarantee**: If external API keys are missing, rate limits occur (`429`), or the network times out, the application automatically switches to a curated local dataset of **24 realistic job postings**, ensuring seamless offline evaluation and live demos.

5. **Full-Stack REST Architecture & Modern Dashboard**:
   - **FastAPI** backend with CORS middleware, lifespan model warming, and interactive Swagger docs at `/docs`.
   - **Streamlit** frontend dashboard featuring modern visual aesthetics, dark-slate glassmorphism cards, interactive probability gauges, one-click pre-packaged demo profiles, and instant filtering.

---

## 🏗️ Project Architecture & Directory Structure

```
job suggetion_AI/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application, CORS, routers, and error handlers
│   ├── schemas.py           # Strict Pydantic v2 data models for API contracts
│   └── config.py            # Typed settings and environment variable management
├── services/
│   ├── __init__.py
│   ├── parser.py            # PDF/DOCX parser with entity extraction & corruption guards
│   ├── classifier.py        # Scikit-learn TF-IDF domain classifier & confidence scorer
│   ├── matcher.py           # Sentence-Transformers semantic embedding & hybrid XAI matcher
│   └── job_service.py       # Asynchronous httpx external API client + mock fallback
├── data/
│   ├── __init__.py
│   ├── skills_taxonomy.py   # 400+ categorized skills across 6 technical domains
│   └── mock_jobs.json       # 24 rich mock job listings with descriptions and requirements
├── frontend/
│   ├── __init__.py
│   └── app.py               # Streamlit interactive UI with custom CSS and XAI badges
├── sample_resumes/          # Pre-packaged sample resumes for 1-click testing
│   ├── sample_data_scientist.pdf
│   ├── sample_cloud_devops.docx
│   └── corrupted_sample.pdf
├── scripts/
│   └── generate_samples.py  # Utility generator for sample resumes
├── tests/
│   ├── __init__.py
│   ├── test_parser.py       # Tests for PDF/DOCX parsing and corrupted file handling
│   ├── test_matcher.py      # Tests for domain classification, cosine similarity, & XAI
│   └── test_api.py          # FastAPI TestClient endpoint integration tests
├── .env.example             # Template for environment configuration
├── .gitignore               # Version control exclusion rules
├── requirements.txt         # Pinned production dependencies
└── README.md                # Comprehensive documentation
```

---

## 🚀 Quickstart & Installation

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.10 through 3.14)
- Git installed on your system

### 2. Clone or Navigate to Project
```bash
git clone <your-repository-url>
cd "job suggetion_AI"
```

### 3. Create and Activate Virtual Environment
**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
*(On Windows PowerShell: `Copy-Item .env.example .env`)*

By default, `.env` works completely offline with rich mock jobs! If you want live job market data from RapidAPI JSearch:
```env
RAPIDAPI_KEY=your_rapidapi_key_here
RAPIDAPI_HOST=jsearch.p.rapidapi.com
```

---

## 🏃 Running the Application

### Option A: Launch Streamlit Frontend (Recommended for Demos)
Run the Streamlit frontend directly. It connects to the FastAPI backend if running, or seamlessly falls back to embedded local services:
```bash
streamlit run frontend/app.py
```
Open your browser at **http://localhost:8501**.

### Option B: Launch FastAPI Backend Server
Run the FastAPI REST server:
```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive Swagger UI: **`http://127.0.0.1:8000/docs`**
- Alternative ReDoc: **`http://127.0.0.1:8000/redoc`**

---

## 🧪 Running Automated Tests

Run the full pytest suite (13 automated tests covering parsing, entity extraction, corruption handling, AI classification, semantic matching, and API endpoints):

```bash
pytest tests/ -v
```

---

## 📡 RESTful API Documentation

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Service health status, active model, and mock dataset count |
| `POST` | `/api/v1/analyze-resume` | Ingests PDF/DOCX, parses entities, predicts domain, and returns ranked job matches with XAI badges |
| `POST` | `/api/v1/parse-resume` | Extracts raw text and entities (Name, Email, Skills, Experience) |
| `GET` | `/api/v1/jobs` | Queries job listings with optional domain and keyword search |

### Example cURL Request (`/api/v1/analyze-resume`):
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/analyze-resume?top_k=5" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample_resumes/sample_data_scientist.pdf;type=application/pdf"
```

---

## 🐙 Git & GitHub Remote Setup

To publish this local repository to your remote GitHub account, run the following commands in your terminal:

```bash
# 1. Verify git status
git status

# 2. Add your remote repository origin (replace with your actual GitHub repo URL)
git remote add origin https://github.com/<your-username>/<your-repo-name>.git

# 3. Rename branch to main (if not already main)
git branch -M main

# 4. Push all commits to your remote GitHub repository
git push -u origin main
```

---

## 🛡️ License
Distributed under the MIT License. See `LICENSE` for details.
