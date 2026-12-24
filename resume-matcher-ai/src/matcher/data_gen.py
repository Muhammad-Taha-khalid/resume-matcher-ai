"""Generate deterministic synthetic data for Resume Matcher AI."""

import json
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any


CITIES = [
    "Karachi",
    "Hyderabad",
    "Mirpurkhas",
    "Lahore",
    "Islamabad",
    "Peshawar",
]

SKILLS = [
    "Python",
    "python ",
    "Java",
    "SQL",
    "Machine Learning",
    "ML",
    "Deep Learning",
    "FastAPI",
    "Node.js",
    "NodeJS",
    "React",
    "Data Analysis",
    "Excel",
    "TensorFlow",
    "Scikit-learn",
    "Git",
    "HTML",
    "CSS",
]

JOB_TITLES = [
    "Python Developer",
    "Machine Learning Engineer",
    "Data Analyst",
    "AI Engineer",
    "Backend Developer",
    "Junior Software Engineer",
    "Data Scientist",
    "FastAPI Developer",
]


def generate_dataset(seed: int = 42) -> dict[str, list[dict[str, Any]]]:
    """Return 300 candidates, 60 jobs, and 1,200 application outcomes."""
    rng = random.Random(seed)

    start_date = date(2025, 1, 1)
    end_date = date(2025, 6, 30)
    date_span = (end_date - start_date).days

    candidates = []
    for index in range(300):
        years_exp = rng.choice([0, 0, 0, 1, 2, 3, 4, 5, 6, 7])
        raw_skills = rng.sample(SKILLS, k=rng.randint(2, 7))
        candidates.append(
            {
                "candidate_id": f"C{index + 1:03d}",
                "city": rng.choice(CITIES),
                "years_exp": years_exp,
                "raw_skills": raw_skills,
                "resume_text": (
                    f"Candidate with {years_exp} years of experience. "
                    f"Skills: {', '.join(raw_skills)}"
                ),
            }
        )

    jobs = []
    for index in range(60):
        required_skills = rng.sample(SKILLS, k=rng.randint(2, 4))
        preferred_skills = rng.sample(SKILLS, k=rng.randint(1, 3))
        created_date = start_date + timedelta(days=rng.randint(0, date_span))
        jobs.append(
            {
                "job_id": f"J{index + 1:03d}",
                "title": rng.choice(JOB_TITLES),
                "required_skills": required_skills,
                "preferred_skills": preferred_skills,
                "created_at": created_date.isoformat(),
            }
        )

    all_pairs = [
        (candidate["candidate_id"], job["job_id"])
        for candidate in candidates
        for job in jobs
    ]
    selected_pairs = rng.sample(all_pairs, k=1200)

    outcomes = []
    for candidate_id, job_id in selected_pairs:
        applied_day = start_date + timedelta(days=rng.randint(0, date_span))
        applied_time = time(
            hour=rng.randint(0, 23),
            minute=rng.randint(0, 59),
            second=rng.randint(0, 59),
        )
        applied_at = datetime.combine(applied_day, applied_time)
        outcomes.append(
            {
                "candidate_id": candidate_id,
                "job_id": job_id,
                "applied_at": applied_at.isoformat(),
                "shortlisted": rng.choice([0, 1]),
            }
        )

    return {
        "candidates": candidates,
        "jobs": jobs,
        "outcomes": outcomes,
    }


def save_dataset(
    dataset: dict[str, list[dict[str, Any]]],
    output_dir: str | Path = "data/synthetic",
) -> None:
    """Write each dataset collection to a JSON Lines file."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for name, records in dataset.items():
        file_path = output_path / f"{name}.jsonl"
        with file_path.open("w", encoding="utf-8", newline="\n") as file:
            for record in records:
                file.write(
                    json.dumps(record, ensure_ascii=False, separators=(",", ":"))
                    + "\n"
                )


if __name__ == "__main__":
    generated = generate_dataset(seed=42)
    save_dataset(generated)

    for dataset_name, records in generated.items():
        print(f"{dataset_name}: {len(records)} records")

    print("Dataset generated successfully.")
