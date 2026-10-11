"""
Semantic Job Recommendation and Matching Engine (Hybrid Approach).
Uses Sentence-Transformers ('all-MiniLM-L6-v2') for semantic vector embeddings,
Cosine Similarity for relevance scoring, combined with explicit skill match ratios.
Provides Explainable AI (XAI) insights: Matched Skills (Green) & Missing Critical Skills (Red).
"""

from typing import Dict, List, Any, Optional, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.config import settings
from backend.schemas import ExplainableSkillGap, JobMatchRecommendation

# Sentence-Transformers lazy/singleton loader
_MODEL_INSTANCE = None
_MODEL_LOADED = False


def get_embedding_model():
    """Lazily load Sentence-Transformers model to avoid startup bottlenecks."""
    global _MODEL_INSTANCE, _MODEL_LOADED
    if _MODEL_INSTANCE is None:
        try:
            from sentence_transformers import SentenceTransformer
            # Load with cpu device by default or configured device
            _MODEL_INSTANCE = SentenceTransformer(settings.EMBEDDING_MODEL_NAME, device=settings.DEVICE)
            _MODEL_LOADED = True
        except Exception as e:
            print(f"[Matcher Warning] Could not load SentenceTransformer model ({e}). Fallback to TF-IDF enabled.")
            _MODEL_INSTANCE = None
            _MODEL_LOADED = False
    return _MODEL_INSTANCE


class SemanticMatcher:
    """Hybrid Semantic & Skill Matcher with Explainable AI insights."""

    def __init__(self):
        self.job_embeddings_cache: Dict[str, np.ndarray] = {}
        self.tfidf_fallback = TfidfVectorizer(stop_words="english", max_features=3000)
        self.tfidf_fitted = False

    def is_transformer_loaded(self) -> bool:
        """Check if SentenceTransformer model is currently loaded in memory."""
        global _MODEL_LOADED
        return _MODEL_LOADED or (_MODEL_INSTANCE is not None)

    def compute_embedding(self, text: str) -> Optional[np.ndarray]:
        """Compute 384-dimensional dense semantic embedding using SentenceTransformer."""
        model = get_embedding_model()
        if model is not None:
            try:
                # Truncate text reasonably for transformer max sequence length (256-512 tokens)
                truncated_text = text[:2000]
                embedding = model.encode(truncated_text, convert_to_numpy=True, normalize_embeddings=True)
                return embedding
            except Exception as e:
                print(f"[Matcher Error] Failed encoding text with SentenceTransformer: {e}")
        return None

    def calculate_xai_skills(
        self, candidate_skills: List[str], job_required_skills: List[str]
    ) -> ExplainableSkillGap:
        """
        Explainable AI (XAI) Skill Gap Breakdown:
        - Matched Skills (Green): Required or preferred skills present in resume.
        - Missing Critical Skills (Red): Required skills the candidate lacks.
        - Skill Match Ratio: Fraction of required skills covered.
        """
        if not job_required_skills:
            return ExplainableSkillGap(
                matched_skills=candidate_skills[:5],
                missing_critical_skills=[],
                skill_match_ratio=1.0
            )

        candidate_skills_lower = {s.lower() for s in candidate_skills}

        matched = []
        missing = []

        for req in job_required_skills:
            if req.lower() in candidate_skills_lower:
                matched.append(req)
            else:
                missing.append(req)

        # Ratio of required skills matched
        ratio = len(matched) / len(job_required_skills) if job_required_skills else 1.0

        return ExplainableSkillGap(
            matched_skills=matched,
            missing_critical_skills=missing,
            skill_match_ratio=round(ratio, 4)
        )

    def match_jobs(
        self,
        resume_text: str,
        candidate_skills: List[str],
        jobs: List[Dict[str, Any]],
        target_domain: Optional[str] = None,
        top_k: int = 10
    ) -> List[JobMatchRecommendation]:
        """
        Evaluate candidate against job postings using hybrid scoring:
        - 60% Semantic Cosine Relevance
        - 40% Keyword Skill Match Ratio
        - Domain alignment boost if matching primary domain
        """
        if not jobs:
            return []

        # 1. Compute candidate embedding
        resume_emb = self.compute_embedding(resume_text)

        recommendations: List[JobMatchRecommendation] = []

        # Check if fallback TF-IDF needed
        use_tfidf_fallback = (resume_emb is None)
        if use_tfidf_fallback:
            all_texts = [resume_text] + [f"{j.get('title', '')} {j.get('description', '')}" for j in jobs]
            tfidf_matrix = self.tfidf_fallback.fit_transform(all_texts)
            resume_tfidf = tfidf_matrix[0]
            job_tfidf_vectors = tfidf_matrix[1:]

        for idx, job in enumerate(jobs):
            job_id = job.get("id", f"job-{idx}")
            job_desc = job.get("description", "")
            job_title = job.get("title", "")
            combined_job_text = f"{job_title}. {job_desc}"
            required_skills = job.get("required_skills", [])

            # Compute Semantic Similarity
            if not use_tfidf_fallback:
                # Check cache for job embedding
                if job_id not in self.job_embeddings_cache:
                    job_emb = self.compute_embedding(combined_job_text)
                    if job_emb is not None:
                        self.job_embeddings_cache[job_id] = job_emb
                
                job_emb = self.job_embeddings_cache.get(job_id)
                if job_emb is not None and resume_emb is not None:
                    # Dot product of normalized vectors = Cosine similarity
                    sim = float(np.dot(resume_emb, job_emb))
                    # Map [-1, 1] to [0, 1]
                    semantic_score_pct = max(0.0, sim) * 100.0
                else:
                    semantic_score_pct = 50.0
            else:
                sim = float(cosine_similarity(resume_tfidf, job_tfidf_vectors[idx])[0][0])
                semantic_score_pct = max(0.0, sim) * 100.0

            # Compute XAI Skill Gap
            xai = self.calculate_xai_skills(candidate_skills, required_skills)
            skill_score_pct = xai.skill_match_ratio * 100.0

            # Compute Composite Match Score
            sem_weight = settings.SEMANTIC_WEIGHT
            skl_weight = settings.SKILLS_WEIGHT
            overall_score = (sem_weight * semantic_score_pct) + (skl_weight * skill_score_pct)

            # Domain alignment small boost if domain aligns with candidate's predicted domain
            job_domain = job.get("domain", "")
            if target_domain and target_domain.lower() in job_domain.lower():
                overall_score = min(100.0, overall_score * 1.05)

            rec = JobMatchRecommendation(
                job_id=job_id,
                title=job.get("title", "Unknown Title"),
                company=job.get("company", "Confidential"),
                location=job.get("location", "Remote"),
                domain=job_domain,
                salary_range=job.get("salary_range", "Competitive"),
                experience_level=job.get("experience_level", "All Levels"),
                description=job_desc,
                apply_url=job.get("apply_url", "#"),
                semantic_score=round(semantic_score_pct, 1),
                skill_score=round(skill_score_pct, 1),
                overall_match_score=round(overall_score, 1),
                xai_insights=xai
            )
            recommendations.append(rec)

        # Sort descending by overall match score
        recommendations.sort(key=lambda r: r.overall_match_score, reverse=True)
        return recommendations[:top_k]


# Global singleton matcher instance
matcher = SemanticMatcher()
