"""
Comprehensive Technical Skills Taxonomy and Domain Mapping.
Used for entity extraction, domain classification heuristics, and Explainable AI (XAI) skill gap analysis.
"""

from typing import Dict, List, Set
import re

DOMAINS: List[str] = [
    "Software Engineering",
    "Data Science & AI",
    "Cloud & DevOps",
    "UI/UX Design",
    "Product Management",
    "Cybersecurity",
]

DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    "Software Engineering": [
        "software engineer", "full stack", "backend", "frontend", "web developer",
        "system architecture", "rest api", "microservices", "database design",
        "object oriented programming", "oop", "algorithms", "data structures",
        "clean code", "unit testing", "code review", "concurrency", "multithreading"
    ],
    "Data Science & AI": [
        "data scientist", "machine learning engineer", "ai engineer", "deep learning",
        "natural language processing", "nlp", "computer vision", "predictive modeling",
        "data analysis", "statistical analysis", "feature engineering", "neural networks",
        "large language models", "llm", "generative ai", "data pipeline", "eda", "big data"
    ],
    "Cloud & DevOps": [
        "devops engineer", "cloud architect", "site reliability engineer", "sre",
        "infrastructure as code", "iac", "containerization", "kubernetes cluster",
        "continuous integration", "continuous deployment", "ci/cd", "serverless",
        "cloud migration", "monitoring", "observability", "high availability", "disaster recovery"
    ],
    "UI/UX Design": [
        "ui/ux designer", "product designer", "user experience", "user interface",
        "wireframing", "interactive prototyping", "user research", "usability testing",
        "design system", "information architecture", "figma", "visual design",
        "accessibility", "wcag", "human-centered design", "user personas", "journey mapping"
    ],
    "Product Management": [
        "product manager", "technical product manager", "product owner", "scrum master",
        "agile methodology", "product roadmap", "backlog grooming", "stakeholder management",
        "user stories", "go-to-market", "kpis", "okrs", "market research", "a/b testing",
        "feature prioritization", "product strategy", "customer discovery"
    ],
    "Cybersecurity": [
        "cybersecurity engineer", "information security", "infosec", "security analyst",
        "penetration testing", "vulnerability assessment", "incident response",
        "threat intelligence", "soc", "siem", "firewall", "zero trust", "cryptography",
        "identity and access management", "iam", "iso 27001", "soc 2", "compliance", "ethical hacking"
    ],
}

SKILLS_BY_DOMAIN: Dict[str, List[str]] = {
    "Software Engineering": [
        "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust", "PHP", "Ruby", "Kotlin", "Swift",
        "React", "React Native", "Vue.js", "Angular", "Next.js", "Svelte", "Node.js", "Express.js", "FastAPI",
        "Django", "Flask", "Spring Boot", "ASP.NET", "Ruby on Rails", "NestJS", "GraphQL", "RESTful APIs", "gRPC",
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Cassandra", "DynamoDB", "Elasticsearch",
        "SQL", "Git", "GitHub", "GitLab", "Docker", "Kafka", "RabbitMQ", "Celery", "Microservices",
        "Design Patterns", "Clean Architecture", "OOP", "Data Structures", "Algorithms", "TDD", "Jest", "PyTest"
    ],
    "Data Science & AI": [
        "Python", "R", "SQL", "Pandas", "NumPy", "Scipy", "Scikit-Learn", "PyTorch", "TensorFlow", "Keras",
        "XGBoost", "LightGBM", "CatBoost", "OpenCV", "NLTK", "Spacy", "Hugging Face", "Transformers",
        "BERT", "Sentence-Transformers", "LangChain", "LlamaIndex", "Vector Databases", "ChromaDB", "Pinecone", "FAISS",
        "Data Visualization", "Matplotlib", "Seaborn", "Plotly", "Tableau", "Power BI",
        "BigQuery", "Snowflake", "Apache Spark", "PySpark", "Hadoop", "Airflow", "MLflow", "DVC", "W&B",
        "Statistical Modeling", "Hypothesis Testing", "Deep Learning", "Generative AI", "Prompt Engineering"
    ],
    "Cloud & DevOps": [
        "AWS", "Amazon Web Services", "Microsoft Azure", "Google Cloud Platform", "GCP",
        "Docker", "Kubernetes", "K8s", "Helm", "Terraform", "Ansible", "Puppet", "Chef",
        "Linux", "Bash", "Shell Scripting", "CI/CD", "GitHub Actions", "GitLab CI", "Jenkins", "ArgoCD",
        "Prometheus", "Grafana", "Datadog", "New Relic", "ELK Stack", "CloudWatch", "OpenTelemetry",
        "Nginx", "Apache", "Traefik", "HAProxy", "AWS Lambda", "Serverless", "CloudFormation",
        "Networking", "TCP/IP", "DNS", "Load Balancing", "VPC", "Site Reliability Engineering", "SRE"
    ],
    "UI/UX Design": [
        "Figma", "Sketch", "Adobe XD", "InVision", "Framer", "Miro", "Axure RP", "Photoshop", "Illustrator",
        "Wireframing", "Prototyping", "User Research", "Usability Testing", "Design Systems", "Component Libraries",
        "Information Architecture", "Visual Design", "Interaction Design", "User Flow", "Journey Mapping",
        "Responsive Design", "Mobile-First Design", "Accessibility", "WCAG", "Typography", "Color Theory",
        "HTML5", "CSS3", "Sass", "Tailwind CSS", "Bootstrap", "Storybook", "Design Thinking"
    ],
    "Product Management": [
        "Agile", "Scrum", "Kanban", "JIRA", "Confluence", "Asana", "Trello", "Linear", "ProductBoard",
        "Product Roadmap", "User Stories", "PRD", "Product Requirements Document", "Backlog Grooming",
        "Sprint Planning", "Stakeholder Management", "Product Analytics", "Mixpanel", "Amplitude", "Google Analytics",
        "A/B Testing", "KPI Tracking", "OKRs", "Customer Discovery", "User Interviews", "Market Analysis",
        "Competitive Analysis", "Go-To-Market Strategy", "Prioritization Frameworks", "RICE Scoring", "MoSCoW"
    ],
    "Cybersecurity": [
        "Network Security", "Penetration Testing", "Ethical Hacking", "Vulnerability Assessment",
        "SIEM", "Splunk", "QRadar", "SOC Operations", "Incident Response", "Threat Intelligence",
        "Wireshark", "Nmap", "Metasploit", "Burp Suite", "Kali Linux", "Firewalls", "IDS/IPS",
        "Cryptography", "Public Key Infrastructure", "PKI", "SSL/TLS", "Identity and Access Management", "IAM",
        "Active Directory", "Zero Trust", "Cloud Security", "OWASP Top 10", "ISO 27001", "SOC 2", "NIST", "CIS Controls"
    ],
}

# Aggregate all unique canonical skills
ALL_SKILLS: Set[str] = set()
for skills in SKILLS_BY_DOMAIN.values():
    ALL_SKILLS.update(skills)

# Build normalized mapping for fast case-insensitive lookup
# e.g., 'react.js' -> 'React', 'k8s' -> 'Kubernetes', 'aws' -> 'AWS'
ALIAS_MAPPING: Dict[str, str] = {
    "react.js": "React",
    "reactjs": "React",
    "react native": "React Native",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "angularjs": "Angular",
    "golang": "Go",
    "k8s": "Kubernetes",
    "kube": "Kubernetes",
    "amazon web services": "AWS",
    "google cloud": "Google Cloud Platform",
    "azure": "Microsoft Azure",
    "postgre": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mongo": "MongoDB",
    "scikit learn": "Scikit-Learn",
    "sklearn": "Scikit-Learn",
    "tf": "TensorFlow",
    "sentence transformers": "Sentence-Transformers",
    "ci cd": "CI/CD",
    "cicd": "CI/CD",
    "ui ux": "UI/UX",
    "llms": "Large Language Models",
    "genai": "Generative AI",
    "gen ai": "Generative AI",
    "pm": "Product Management",
}

for s in ALL_SKILLS:
    ALIAS_MAPPING[s.lower()] = s


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract technical skills from text using boundary-safe regex matching
    against the comprehensive skills taxonomy and aliases.
    """
    if not text:
        return []

    found_skills: Set[str] = set()
    # Normalize common separators into spaces
    cleaned_text = f" {text} ".replace("/", " ").replace(",", " ").replace(";", " ").replace(":", " ")

    # Check for presence of skills with whitespace boundaries
    delims = r"[\s\(\)\[\]]"
    for alias_lower, canonical in ALIAS_MAPPING.items():
        escaped_alias = re.escape(alias_lower)
        pattern = rf"(?i)(?<={delims})({escaped_alias})(?={delims}|$)"
        if re.search(pattern, cleaned_text):
            found_skills.add(canonical)

    return sorted(list(found_skills))


def get_domain_for_skill(skill: str) -> List[str]:
    """Return all domains that include the given canonical skill."""
    domains = []
    for domain, skills in SKILLS_BY_DOMAIN.items():
        if skill in skills or skill.lower() in [s.lower() for s in skills]:
            domains.append(domain)
    return domains
