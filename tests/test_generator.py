"""Synthetic contract generator behaviour."""

from __future__ import annotations

from src.config import CLAUSES, FEATURE_NAMES, TARGET
from src.generator import build_dataset, label_counts


def test_build_dataset_returns_requested_rows():
    rows = build_dataset(train_per_clause=20, test_per_clause=5, seed=3)
    assert len(rows) == 150
    assert sum(row["split"] == "train" for row in rows) == 120
    assert sum(row["split"] == "test" for row in rows) == 30


def test_build_dataset_is_deterministic():
    first = build_dataset(train_per_clause=15, test_per_clause=5, seed=11)
    second = build_dataset(train_per_clause=15, test_per_clause=5, seed=11)
    assert first == second


def test_different_seeds_produce_different_rows():
    first = build_dataset(train_per_clause=10, test_per_clause=4, seed=1)
    second = build_dataset(train_per_clause=10, test_per_clause=4, seed=2)
    assert first != second


def test_every_excerpt_has_the_full_schema():
    rows = build_dataset(train_per_clause=8, test_per_clause=3, seed=5)
    expected = set(FEATURE_NAMES + [TARGET, "split", "excerpt_id"])
    for row in rows:
        assert set(row) == expected
        assert row[TARGET] in CLAUSES
        assert row["text"].strip()
        assert row["word_count"] >= 25
        assert row["sentence_count"] >= 3
        assert row["defined_term_count"] >= 0
        assert row["obligation_count"] >= 0
        assert row["monetary_amount_count"] >= 0
        assert row["cross_reference_count"] >= 0


def test_excerpt_ids_are_unique_after_shuffle():
    rows = build_dataset(train_per_clause=10, test_per_clause=4, seed=9)
    ids = [row["excerpt_id"] for row in rows]
    assert len(ids) == len(set(ids))
    assert ids == [f"E{index:05d}" for index in range(len(rows))]


def test_label_counts_cover_every_clause():
    rows = build_dataset(train_per_clause=40, test_per_clause=10, seed=9)
    train_counts = label_counts(rows, "train")
    test_counts = label_counts(rows, "test")
    assert set(train_counts) == set(CLAUSES.values())
    assert sum(train_counts.values()) == 240
    assert sum(test_counts.values()) == 60
    assert sum(label_counts(rows).values()) == 300
