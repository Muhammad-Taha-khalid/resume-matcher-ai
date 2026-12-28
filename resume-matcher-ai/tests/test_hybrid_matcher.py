from src.matcher.ranking.hybrid_matcher import hybrid_match


def test_mandatory_skill_cap():
    candidate = {
        "skills": ["python"],
        "resume_text": "Python developer",
        "experience_years": 2
    }

    job = {
        "mandatory_skills": ["python", "java", "sql"],
        "preferred_skills": ["docker"],
        "description": "Python Java SQL developer",
        "experience_years": 2
    }

    result = hybrid_match(candidate, job)

    assert result["score"] <= 55.0


def test_score_and_components_are_bounded():
    candidate = {
        "skills": ["python", "java", "sql", "docker"],
        "resume_text": "Python Java SQL Docker developer",
        "experience_years": 3
    }

    job = {
        "mandatory_skills": ["python", "java", "sql"],
        "preferred_skills": ["docker"],
        "description": "Python Java SQL Docker developer",
        "experience_years": 3
    }

    result = hybrid_match(candidate, job)

    assert 0.0 <= result["score"] <= 100.0

    for value in result["components"].values():
        assert 0.0 <= value <= 100.0
