import json
from pathlib import Path


OUTPUT_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "evaluation"
    / "golden_v1.jsonl"
)

ROLE_FAMILIES = {
    "AI_ML": {
        "mandatory": ["Python", "SQL", "ML", "Scikit-learn"],
        "preferred": ["TensorFlow", "Data Analysis"],
        "description": "Python SQL machine learning Scikit-learn model development",
        "profiles": [
            (["Python", "SQL", "ML", "Scikit-learn", "TensorFlow"], 3, False),
            (["Python", "SQL", "ML"], 2, False),
            (["Python", "SQL", "Data Analysis"], 1, False),
            (["Java", "React", "HTML", "CSS"], 0, True),
        ]
    },
    "Backend": {
        "mandatory": ["Python", "FastAPI", "SQL", "Git"],
        "preferred": ["Docker", "Linux"],
        "description": "Python FastAPI SQL backend API development",
        "profiles": [
            (["Python", "FastAPI", "SQL", "Git", "Docker"], 3, False),
            (["Python", "FastAPI", "SQL"], 2, False),
            (["Python", "SQL", "Excel"], 1, False),
            (["React", "HTML", "CSS", "Java"], 0, True),
        ]
    },
    "Frontend": {
        "mandatory": ["JavaScript", "React", "HTML", "CSS"],
        "preferred": ["TypeScript", "Git"],
        "description": "JavaScript React HTML CSS frontend development",
        "profiles": [
            (["JavaScript", "React", "HTML", "CSS", "TypeScript"], 3, False),
            (["JavaScript", "React", "HTML"], 2, False),
            (["HTML", "CSS", "Excel"], 1, False),
            (["Python", "SQL", "ML", "Scikit-learn"], 0, True),
        ]
    },
    "Data": {
        "mandatory": ["Python", "SQL", "Excel", "Data Analysis"],
        "preferred": ["Power BI", "Pandas"],
        "description": "Python SQL Excel data analysis reporting",
        "profiles": [
            (["Python", "SQL", "Excel", "Data Analysis", "Power BI"], 3, False),
            (["Python", "SQL", "Excel"], 2, False),
            (["SQL", "Excel", "Statistics"], 1, False),
            (["React", "CSS", "Java"], 0, True),
        ]
    }
}


def generate_benchmark():
    records = []
    pair_number = 1

    for family, config in ROLE_FAMILIES.items():
        for index in range(30):
            skills, label, hard_negative = config["profiles"][index % 4]

            candidate = {
                "candidate_id": f"GC{pair_number:03d}",
                "skills": skills,
                "resume_text": (
                    "Candidate skills: " + ", ".join(skills)
                ),
                "experience_years": index % 5
            }

            job = {
                "job_id": f"GJ_{family}",
                "mandatory_skills": config["mandatory"],
                "preferred_skills": config["preferred"],
                "description": config["description"],
                "experience_years": 1
            }

            record = {
                "pair_id": f"PAIR{pair_number:03d}",
                "role_family": family,
                "candidate": candidate,
                "job": job,
                "relevance_label": label,
                "hard_negative": hard_negative,
                "rationale": (
                    "Strong match with required skills."
                    if label == 3 else
                    "Good match with some missing required skills."
                    if label == 2 else
                    "Partial or adjacent skill match."
                    if label == 1 else
                    "Different technical skill area. Hard negative."
                )
            }

            records.append(record)
            pair_number += 1

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")

    hard_negatives = sum(
        record["hard_negative"] for record in records
    )

    print("Golden benchmark generated successfully.")
    print(f"Total pairs: {len(records)}")
    print(f"Role families: {len(ROLE_FAMILIES)}")
    print(f"Hard negatives: {hard_negatives}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    generate_benchmark()
