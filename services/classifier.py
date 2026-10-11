"""
AI Resume Classification Engine.
Classifies parsed resume text into a primary professional domain:
- Software Engineering
- Data Science & AI
- Cloud & DevOps
- UI/UX Design
- Product Management
- Cybersecurity

Utilizes scikit-learn TF-IDF feature extraction, domain centroid vectors,
and keyword density distributions to produce accurate confidence scores.
"""

from typing import Dict, List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from data.skills_taxonomy import DOMAINS, DOMAIN_KEYWORDS, SKILLS_BY_DOMAIN


class ResumeClassifier:
    """Classifies resumes into professional tech domains with confidence scoring."""

    def __init__(self):
        self.domains = DOMAINS
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_features=5000,
            sublinear_tf=True
        )
        self._build_domain_profiles()

    def _build_domain_profiles(self):
        """Construct synthetic domain profile documents from domain keywords and skills."""
        domain_corpus = []
        for domain in self.domains:
            keywords = DOMAIN_KEYWORDS.get(domain, [])
            skills = SKILLS_BY_DOMAIN.get(domain, [])
            # Boost keywords and domain title
            profile_text = f"{domain} " * 5 + " ".join(keywords) * 3 + " " + " ".join(skills) * 2
            domain_corpus.append(profile_text)

        self.domain_vectors = self.vectorizer.fit_transform(domain_corpus)

    def classify(self, text: str, extracted_skills: List[str] = None) -> Tuple[str, float, Dict[str, float]]:
        """
        Classify resume text into the most probable domain.

        Returns:
            primary_domain (str)
            confidence_score (float, 0-100)
            domain_distribution (Dict[str, float], percentages)
        """
        if not text or len(text.strip()) == 0:
            default_dist = {d: round(100.0 / len(self.domains), 2) for d in self.domains}
            return self.domains[0], round(100.0 / len(self.domains), 2), default_dist

        # 1. TF-IDF Cosine Similarity against domain profiles
        resume_vec = self.vectorizer.transform([text])
        similarities = cosine_similarity(resume_vec, self.domain_vectors)[0]

        # 2. Heuristic skill-based domain scoring
        skill_scores = np.zeros(len(self.domains))
        if extracted_skills:
            for i, domain in enumerate(self.domains):
                domain_skills_set = set(s.lower() for s in SKILLS_BY_DOMAIN.get(domain, []))
                matched_count = sum(1 for s in extracted_skills if s.lower() in domain_skills_set)
                skill_scores[i] = matched_count

        # Normalize skill scores
        if np.sum(skill_scores) > 0:
            norm_skill_scores = skill_scores / np.sum(skill_scores)
        else:
            norm_skill_scores = np.zeros(len(self.domains))

        # 3. Hybrid blend (65% TF-IDF semantic profile, 35% skill taxonomy count)
        combined_scores = 0.65 * similarities + 0.35 * norm_skill_scores

        # Softmax or probability normalization
        exp_scores = np.exp(combined_scores * 4.0)  # Temperature scaling for clear contrast
        probabilities = exp_scores / np.sum(exp_scores)

        # Build clean percentage distribution
        domain_distribution: Dict[str, float] = {}
        for i, domain in enumerate(self.domains):
            domain_distribution[domain] = round(float(probabilities[i]) * 100.0, 2)

        # Primary domain is argmax
        best_idx = int(np.argmax(probabilities))
        primary_domain = self.domains[best_idx]
        confidence_score = domain_distribution[primary_domain]

        return primary_domain, confidence_score, domain_distribution


# Global singleton classifier instance
classifier = ResumeClassifier()
