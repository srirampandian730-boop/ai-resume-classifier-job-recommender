"""
Resume Ingestion and Parsing Service.
Supports PDF (PyMuPDF & pypdf fallback) and DOCX extraction,
with robust error handling for corrupted, empty, or password-protected files,
and entity extraction for Name, Email, Phone, Years of Experience, Skills, and Education.
"""

import io
import re
from typing import Dict, List, Optional, Tuple, Any

# Optional PDF parsing engines
try:
    import pymupdf as fitz
    PYMUPDF_AVAILABLE = True
except ImportError:
    try:
        import fitz
        PYMUPDF_AVAILABLE = True
    except ImportError:
        PYMUPDF_AVAILABLE = False

try:
    import pypdf
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

from data.skills_taxonomy import extract_skills_from_text


class ResumeParsingError(Exception):
    """Custom exception raised when resume file cannot be processed."""
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ResumeParser:
    """Robust Resume Parser for PDF and DOCX files."""

    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        """
        Extract text from PDF file bytes.
        Handles encrypted, corrupted, or password-protected PDFs gracefully.
        """
        if not file_bytes:
            raise ResumeParsingError("Uploaded file is empty (0 bytes).", status_code=400)

        # 1. Attempt with PyMuPDF (fitz)
        if PYMUPDF_AVAILABLE:
            try:
                doc = fitz.open(stream=file_bytes, filetype="pdf")
                if doc.is_encrypted:
                    raise ResumeParsingError(
                        "PDF is password-protected or encrypted. Please upload an unprotected file.",
                        status_code=422
                    )
                text_pieces = []
                for page in doc:
                    text_pieces.append(page.get_text())
                doc.close()
                extracted = "\n".join(text_pieces).strip()
                if extracted:
                    return extracted
            except ResumeParsingError:
                raise
            except Exception as e:
                # If fitz fails with invalid/corrupted stream, attempt pypdf fallback
                pass

        # 2. Fallback to pypdf
        if PYPDF_AVAILABLE:
            try:
                stream = io.BytesIO(file_bytes)
                reader = pypdf.PdfReader(stream)
                if reader.is_encrypted:
                    raise ResumeParsingError(
                        "PDF is password-protected or encrypted. Please upload an unprotected file.",
                        status_code=422
                    )
                text_pieces = []
                for page in reader.pages:
                    txt = page.extract_text()
                    if txt:
                        text_pieces.append(txt)
                extracted = "\n".join(text_pieces).strip()
                if extracted:
                    return extracted
            except ResumeParsingError:
                raise
            except Exception as e:
                raise ResumeParsingError(
                    f"Corrupted or invalid PDF file format: {str(e)}",
                    status_code=422
                )

        raise ResumeParsingError(
            "Could not extract readable text from PDF. The document may be an image scan or corrupted.",
            status_code=422
        )

    @staticmethod
    def extract_text_from_docx(file_bytes: bytes) -> str:
        """Extract text from DOCX file bytes."""
        if not file_bytes:
            raise ResumeParsingError("Uploaded DOCX file is empty (0 bytes).", status_code=400)

        if not DOCX_AVAILABLE:
            raise ResumeParsingError("DOCX parser library is not installed.", status_code=500)

        try:
            stream = io.BytesIO(file_bytes)
            doc = docx.Document(stream)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        paragraphs.append(row_text)

            extracted = "\n".join(paragraphs).strip()
            if not extracted:
                raise ResumeParsingError("DOCX file does not contain any readable text.", status_code=422)
            return extracted
        except ResumeParsingError:
            raise
        except Exception as e:
            raise ResumeParsingError(f"Corrupted or invalid DOCX document: {str(e)}", status_code=422)

    @classmethod
    def parse_file(cls, filename: str, file_bytes: bytes) -> str:
        """Route to appropriate extractor based on extension."""
        lower_name = filename.lower()
        if lower_name.endswith(".pdf"):
            return cls.extract_text_from_pdf(file_bytes)
        elif lower_name.endswith(".docx"):
            return cls.extract_text_from_docx(file_bytes)
        elif lower_name.endswith(".txt"):
            try:
                return file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                return file_bytes.decode("latin-1", errors="ignore")
        else:
            raise ResumeParsingError(
                f"Unsupported file format '{filename}'. Please upload a .pdf or .docx file.",
                status_code=400
            )

    # --------------------------------------------------------------------------
    # Entity Extraction Parsers
    # --------------------------------------------------------------------------

    @staticmethod
    def extract_email(text: str) -> Optional[str]:
        """Extract email address using standard RFC pattern."""
        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        match = re.search(email_pattern, text)
        return match.group(0) if match else None

    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        """Extract telephone numbers supporting international & domestic formats."""
        phone_patterns = [
            r"(\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})",
            r"(\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})",
            r"(\+?\d{1,3}[-.\s]?\d{10})",
        ]
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                phone_candidate = match.group(0).strip()
                # Ensure it's not a date like 2020-2024
                digits_only = re.sub(r"\D", "", phone_candidate)
                if len(digits_only) >= 10:
                    return phone_candidate
        return None

    @staticmethod
    def extract_name(text: str) -> Optional[str]:
        """
        Extract candidate name using heuristic inspection of top lines.
        Filters out common resume headings, emails, phones, and addresses.
        """
        blacklist_words = {
            "curriculum", "vitae", "resume", "profile", "summary", "contact",
            "experience", "education", "skills", "projects", "certifications",
            "objective", "email", "phone", "linkedin", "github", "address",
            "page", "references", "portfolio"
        }

        lines = [line.strip() for line in text.split("\n") if line.strip()]
        for line in lines[:10]:
            # Clean unwanted symbols
            cleaned = re.sub(r"[^\w\s]", "", line).strip()
            words = cleaned.split()
            if 2 <= len(words) <= 4:
                # Check if words look like a capitalized name
                if all(w[0].isupper() and w.isalpha() for w in words):
                    lower_words = set(w.lower() for w in words)
                    if not lower_words.intersection(blacklist_words):
                        return " ".join(words)
        return "Candidate"

    @staticmethod
    def extract_years_of_experience(text: str) -> float:
        """
        Estimate total years of professional experience using explicit statements
        or year range spans (e.g. 2018 - 2024).
        """
        # 1. Direct explicit mentions: "5+ years of experience", "3 years experience"
        exp_pattern = r"(\d{1,2}(?:\.\d+)?)\s*(?:\+)?\s*(?:years?|yrs?)(?:\s+of)?\s+experience"
        match = re.search(exp_pattern, text, re.IGNORECASE)
        if match:
            try:
                val = float(match.group(1))
                if 0 <= val <= 40:
                    return val
            except ValueError:
                pass

        # 2. Check year ranges like '2019 - 2023', '2018 to Present'
        year_range_pattern = r"\b(199\d|20[0-2]\d)\s*(?:-|–|—|to)\s*(199\d|20[0-2]\d|Present|Current)\b"
        matches = re.findall(year_range_pattern, text, re.IGNORECASE)
        if matches:
            total_years = 0.0
            current_year = 2026
            for start_str, end_str in matches:
                try:
                    start_yr = int(start_str)
                    if end_str.lower() in ("present", "current"):
                        end_yr = current_year
                    else:
                        end_yr = int(end_str)
                    diff = end_yr - start_yr
                    if 0 <= diff <= 30:
                        total_years += diff
                except ValueError:
                    continue
            if total_years > 0:
                # Cap estimated experience reasonably
                return min(round(total_years, 1), 35.0)

        return 2.0  # Safe default baseline if not stated

    @staticmethod
    def extract_education(text: str) -> List[str]:
        """Detect educational degrees, majors, and universities."""
        edu_keywords = [
            r"Bachelor(?:'s)?(?:\s+of\s+[A-Za-z]+)?",
            r"Master(?:'s)?(?:\s+of\s+[A-Za-z]+)?",
            r"B\.?S\.?(?:\s+in\s+[A-Za-z\s]+)?",
            r"M\.?S\.?(?:\s+in\s+[A-Za-z\s]+)?",
            r"B\.?Tech\.?(?:\s+in\s+[A-Za-z\s]+)?",
            r"M\.?Tech\.?",
            r"B\.?E\.?",
            r"M\.?B\.?A\.?",
            r"Ph\.?D\.?",
            r"Computer Science",
            r"Information Technology",
            r"Software Engineering",
            r"Data Science",
            r"Electrical Engineering",
        ]
        found = []
        for kw in edu_keywords:
            matches = re.finditer(kw, text, re.IGNORECASE)
            for m in matches:
                deg = m.group(0).strip()
                if deg not in found:
                    found.append(deg)

        # Limit to top 4 distinct findings
        return found[:4] if found else ["Bachelor of Science in Computer Science (or related)"]

    @classmethod
    def parse_entities(cls, text: str) -> Dict[str, Any]:
        """Run all entity extraction methods and return a unified dictionary."""
        skills = extract_skills_from_text(text)
        return {
            "name": cls.extract_name(text),
            "email": cls.extract_email(text),
            "phone": cls.extract_phone(text),
            "years_of_experience": cls.extract_years_of_experience(text),
            "skills": skills,
            "education": cls.extract_education(text),
            "raw_text_length": len(text),
            "raw_text_preview": text[:300].strip() if text else "",
        }
