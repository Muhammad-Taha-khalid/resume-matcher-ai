"""Tests for the synthetic dataset generator."""

from matcher.data_gen import generate_dataset


def test_dataset_reproducibility():
    first_run = generate_dataset(seed=42)
    second_run = generate_dataset(seed=42)

    assert first_run == second_run


def test_dataset_record_counts():
    dataset = generate_dataset(seed=42)

    assert len(dataset["candidates"]) == 300
    assert len(dataset["jobs"]) == 60
    assert len(dataset["outcomes"]) == 1200


def test_application_pairs_are_unique():
    dataset = generate_dataset(seed=42)
    pairs = [
        (item["candidate_id"], item["job_id"])
        for item in dataset["outcomes"]
    ]

    assert len(pairs) == len(set(pairs))


def test_application_timestamps_cover_six_month_window():
    dataset = generate_dataset(seed=42)

    for outcome in dataset["outcomes"]:
        applied_at = outcome["applied_at"]
        assert "2025-01-01" <= applied_at[:10] <= "2025-06-30"


def test_shortlisted_values_are_binary():
    dataset = generate_dataset(seed=42)

    for outcome in dataset["outcomes"]:
        assert outcome["shortlisted"] in (0, 1)
