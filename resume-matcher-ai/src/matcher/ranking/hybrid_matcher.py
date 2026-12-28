import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


CONFIG_PATH = (
    Path(__file__).resolve().parents[3]
    / "config"
    / "matching_config.json"
)


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf8") as file:
        return json.load(file)


def calculate_coverage(required, candidate):
    required_set = set(required)
    candidate_set = set(candidate)

    if not required_set:
        return 1.0

    matched = required_set & candidate_set
    return len(matched) / len(required_set)


def calculate_text_similarity(resume_text, job_text):
    if not resume_text.strip() or not job_text.strip():
        return 0.0

    vectorizer = TfidfVectorizer(
        sublinear_tf=True,
        ngram_range=(1, 2),
        stop_words="english"
    )

    vectors = vectorizer.fit_transform([resume_text, job_text])

    return float(
        cosine_similarity(vectors[0], vectors[1])[0][0]
    )


def hybrid_match(candidate, job):
    config = load_config()
    weights = config["weights"]

    candidate_skills = set(candidate["skills"])
    mandatory = set(job["mandatory_skills"])
    preferred = set(job.get("preferred_skills", []))

    matched_required = sorted(candidate_skills & mandatory)
    missing_required = sorted(mandatory - candidate_skills)
    matched_preferred = sorted(candidate_skills & preferred)

    mandatory_coverage = calculate_coverage(
        mandatory, candidate_skills
    )

    preferred_coverage = calculate_coverage(
        preferred, candidate_skills
    )

    text_similarity = calculate_text_similarity(
        candidate["resume_text"],
        job["description"]
    )

    required_experience = job.get("experience_years", 0)
    candidate_experience = candidate.get("experience_years", 0)

    if required_experience <= 0:
        experience_alignment = 1.0
    else:
        experience_alignment = min(
            candidate_experience / required_experience, 1.0
        )

    components = {
         "mandatory_skill_coverage": round(min(mandatory_coverage * 100, 100.0), 2),
         "preferred_skill_coverage": round(min(preferred_coverage * 100, 100.0), 2),
         "text_similarity_cosine": round(min(text_similarity * 100, 100.0), 2),
        "experience_alignment": round(min(experience_alignment * 100, 100.0), 2)
    }

    score = (
        weights["mandatory"] * mandatory_coverage
        + weights["preferred"] * preferred_coverage
        + weights["text_similarity"] * text_similarity
        + weights["experience"] * experience_alignment
    ) * 100

    if mandatory_coverage < config["mandatory_skill_threshold"]:
        score = min(score, config["mandatory_score_cap"])

    return {
        "score": round(score, 2),
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "components": components
    }
