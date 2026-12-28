
import json
import math
from pathlib import Path

from src.matcher.ranking.hybrid_matcher import hybrid_match


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "evaluation"
    / "golden_v1.jsonl"
)


def load_benchmark():
    records = []

    with open(DATA_PATH, "r", encoding="utf8") as file:
        for line in file:
            records.append(json.loads(line))

    return records


def precision_at_5(ranked_records):
    top_five = ranked_records[:5]

    relevant = sum(
        1 for record in top_five
        if record["relevance_label"] >= 2
    )

    return relevant / 5


def dcg_at_10(ranked_records):
    score = 0.0

    for position, record in enumerate(ranked_records[:10], start=1):
        relevance = record["relevance_label"]

        score += (
            (2 ** relevance - 1)
            / math.log2(position + 1)
        )

    return score


def ndcg_at_10(ranked_records):
    actual_dcg = dcg_at_10(ranked_records)

    ideal_records = sorted(
        ranked_records,
        key=lambda record: record["relevance_label"],
        reverse=True
    )

    ideal_dcg = dcg_at_10(ideal_records)

    if ideal_dcg == 0:
        return 0.0

    return actual_dcg / ideal_dcg


def evaluate():
    records = load_benchmark()

    families = sorted({
        record["role_family"] for record in records
    })

    results = {
        "baseline": [],
        "hybrid": []
    }

    for family in families:
        family_records = [
            record for record in records
            if record["role_family"] == family
        ]

        baseline_ranked = sorted(
            family_records,
            key=lambda record: (
                len(
                    set(record["candidate"]["skills"])
                    & set(record["job"]["mandatory_skills"])
                )
                / max(len(record["job"]["mandatory_skills"]), 1)
            ),
            reverse=True
        )

        hybrid_ranked = sorted(
            family_records,
            key=lambda record: hybrid_match(
                record["candidate"],
                record["job"]
            )["score"],
            reverse=True
        )

        results["baseline"].append({
            "precision": precision_at_5(baseline_ranked),
            "ndcg": ndcg_at_10(baseline_ranked)
        })

        results["hybrid"].append({
            "precision": precision_at_5(hybrid_ranked),
            "ndcg": ndcg_at_10(hybrid_ranked)
        })

    print("\nBENCHMARK RESULTS")
    print("=" * 45)

    for method, scores in results.items():
        avg_precision = sum(
            item["precision"] for item in scores
        ) / len(scores)

        avg_ndcg = sum(
            item["ndcg"] for item in scores
        ) / len(scores)

        print(f"\n{method.upper()}")
        print(f"Precision@5: {avg_precision:.4f}")
        print(f"NDCG@10:     {avg_ndcg:.4f}")

    print("\nEvaluation completed.")


if __name__ == "__main__":
    evaluate()
