"""
Utility script to generate realistic sample PDF and DOCX resumes for testing.
"""

from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import docx

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "sample_resumes"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)


def create_sample_pdf():
    pdf_path = SAMPLES_DIR / "sample_data_scientist.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 750, "Marcus Sterling")
    c.setFont("Helvetica", 10)
    c.drawString(50, 735, "marcus.sterling@datascience.ai | +1 (415) 890-4321 | San Francisco, CA")
    
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, 705, "PROFESSIONAL SUMMARY")
    c.setFont("Helvetica", 10)
    c.drawString(50, 690, "Senior Data Scientist & AI Specialist with 6+ years of experience building deep learning")
    c.drawString(50, 675, "models, semantic search engines, and enterprise RAG systems with Sentence-Transformers.")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, 645, "TECHNICAL SKILLS")
    c.setFont("Helvetica", 10)
    c.drawString(50, 630, "Languages & Frameworks: Python, PyTorch, Scikit-Learn, Pandas, NumPy, Hugging Face, Transformers")
    c.drawString(50, 615, "AI & Vector Search: Sentence-Transformers, Vector Databases, ChromaDB, Pinecone, FAISS, LangChain")
    c.drawString(50, 600, "Big Data & MLOps: SQL, BigQuery, Snowflake, Apache Spark, MLflow, Docker, Airflow")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, 570, "EXPERIENCE")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, 555, "Senior Machine Learning Engineer | Cognitive AI Labs (2021 - Present)")
    c.setFont("Helvetica", 10)
    c.drawString(50, 540, "- Built semantic retrieval engine using all-MiniLM-L6-v2 embeddings and ChromaDB.")
    c.drawString(50, 525, "- Deployed real-time inference models using FastAPI and Docker on AWS.")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, 495, "EDUCATION")
    c.setFont("Helvetica", 10)
    c.drawString(50, 480, "Master of Science in Computer Science | Stanford University (2020)")
    c.drawString(50, 465, "Bachelor of Science in Data Science | UC Berkeley (2018)")
    
    c.save()
    print(f"Created {pdf_path}")


def create_sample_docx():
    docx_path = SAMPLES_DIR / "sample_cloud_devops.docx"
    doc = docx.Document()
    doc.add_heading("Elena Rostova", 0)
    doc.add_paragraph("elena.rostova@cloudops.io | +1 (206) 789-0123 | Seattle, WA")
    
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph("Cloud & DevOps Architect with 5+ years of hands-on experience designing Kubernetes clusters, automated CI/CD pipelines, and infrastructure-as-code on AWS.")

    doc.add_heading("Technical Skills", level=1)
    doc.add_paragraph("Cloud & Infrastructure: AWS, Kubernetes, Docker, Terraform, Helm, Ansible, Linux, Bash")
    doc.add_paragraph("CI/CD & Observability: GitHub Actions, Jenkins, CI/CD, Prometheus, Grafana, Datadog")
    doc.add_paragraph("Networking & Systems: Networking, TCP/IP, VPC, Site Reliability Engineering, Python")

    doc.add_heading("Experience", level=1)
    doc.add_paragraph("Lead DevOps Engineer | CloudForge Systems (2020 - Present)")
    doc.add_paragraph("Automated zero-downtime blue/green Kubernetes deployments via Terraform and GitHub Actions.")

    doc.add_heading("Education", level=1)
    doc.add_paragraph("Bachelor of Science in Information Technology | University of Washington (2019)")

    doc.save(str(docx_path))
    print(f"Created {docx_path}")


def create_corrupted_file():
    corrupted_path = SAMPLES_DIR / "corrupted_sample.pdf"
    with open(corrupted_path, "wb") as f:
        f.write(b"%PDF-1.4\n%%Invalid Header and Truncated Corrupted Content\x00\xff\xfe\xaa")
    print(f"Created {corrupted_path}")


if __name__ == "__main__":
    create_sample_pdf()
    create_sample_docx()
    create_corrupted_file()
