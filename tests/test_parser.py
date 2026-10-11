"""
Unit tests for Resume Parser and Entity Extraction.
"""

from pathlib import Path
import pytest
from services.parser import ResumeParser, ResumeParsingError

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "sample_resumes"


def test_parse_sample_pdf():
    pdf_path = SAMPLES_DIR / "sample_data_scientist.pdf"
    assert pdf_path.exists(), "Sample PDF must exist"
    
    with open(pdf_path, "rb") as f:
        file_bytes = f.read()

    text = ResumeParser.parse_file("sample_data_scientist.pdf", file_bytes)
    assert "Marcus Sterling" in text
    assert "marcus.sterling@datascience.ai" in text

    entities = ResumeParser.parse_entities(text)
    assert entities["name"] == "Marcus Sterling"
    assert entities["email"] == "marcus.sterling@datascience.ai"
    assert "Python" in entities["skills"]
    assert "PyTorch" in entities["skills"]
    assert entities["years_of_experience"] >= 3.0


def test_parse_sample_docx():
    docx_path = SAMPLES_DIR / "sample_cloud_devops.docx"
    assert docx_path.exists(), "Sample DOCX must exist"

    with open(docx_path, "rb") as f:
        file_bytes = f.read()

    text = ResumeParser.parse_file("sample_cloud_devops.docx", file_bytes)
    assert "Elena Rostova" in text
    assert "Kubernetes" in text

    entities = ResumeParser.parse_entities(text)
    assert entities["email"] == "elena.rostova@cloudops.io"
    assert "AWS" in entities["skills"]
    assert "Docker" in entities["skills"]
    assert "Kubernetes" in entities["skills"]


def test_empty_file_error():
    with pytest.raises(ResumeParsingError) as exc_info:
        ResumeParser.parse_file("empty.pdf", b"")
    assert exc_info.value.status_code == 400


def test_corrupted_pdf_error():
    corrupted_path = SAMPLES_DIR / "corrupted_sample.pdf"
    with open(corrupted_path, "rb") as f:
        corrupted_bytes = f.read()

    with pytest.raises(ResumeParsingError) as exc_info:
        ResumeParser.parse_file("corrupted_sample.pdf", corrupted_bytes)
    assert exc_info.value.status_code == 422


def test_unsupported_file_extension():
    with pytest.raises(ResumeParsingError) as exc_info:
        ResumeParser.parse_file("malicious.exe", b"binarycontent")
    assert exc_info.value.status_code == 400
