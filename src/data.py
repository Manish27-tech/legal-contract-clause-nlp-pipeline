"""CSV loading, validation and dataset summaries."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import (
    CLAUSE_CODES,
    CLAUSES,
    DATASET_PATH,
    FEATURE_NAMES,
    STAT_FEATURES,
    TARGET,
    TEXT_COLUMN,
)


def load_dataset(path: str | Path | None = None) -> dict[str, pd.DataFrame]:
    dataset_path = Path(path or DATASET_PATH)
    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {dataset_path}. Run `python scripts/build_dataset.py`."
        )
    frame = pd.read_csv(dataset_path)
    required = set(FEATURE_NAMES + [TARGET, "split"])
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"dataset missing columns: {sorted(missing)}")
    if not set(frame["split"].unique()).issubset({"train", "test"}):
        raise ValueError("split column must contain train or test")
    if not set(frame[TARGET].unique()).issubset(set(CLAUSE_CODES)):
        raise ValueError("target must contain supported clause codes")
    if frame[FEATURE_NAMES].isna().any().any():
        raise ValueError("dataset contains missing feature values")
    if (frame[TEXT_COLUMN].str.strip() == "").any():
        raise ValueError("dataset contains empty contract excerpts")
    train = frame[frame["split"] == "train"]
    test = frame[frame["split"] == "test"]
    if len(train) == 0 or len(test) == 0:
        raise ValueError("dataset must contain non-empty train and test splits")
    if set(CLAUSE_CODES) - set(train[TARGET].unique()) or set(CLAUSE_CODES) - set(
        test[TARGET].unique()
    ):
        raise ValueError("each split must contain every supported clause")
    return {
        "train": train.drop(columns=["split"]).reset_index(drop=True),
        "test": test.drop(columns=["split"]).reset_index(drop=True),
    }


def split_features_target(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    return frame[FEATURE_NAMES].copy(), frame[TARGET].astype(str)


def dataset_summary(data: dict[str, pd.DataFrame]) -> dict:
    train = data["train"]
    test = data["test"]
    clauses = []
    for code in CLAUSE_CODES:
        train_rows = int((train[TARGET] == code).sum())
        test_rows = int((test[TARGET] == code).sum())
        clauses.append(
            {
                "code": code,
                "name": CLAUSES[code],
                "train_rows": train_rows,
                "test_rows": test_rows,
                "share_train": round(train_rows / max(len(train), 1), 4),
            }
        )
    return {
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "clause_count": len(CLAUSE_CODES),
        "clauses": clauses,
        "stat_features": STAT_FEATURES,
        "mean_word_count_train": round(float(train["word_count"].mean()), 1),
        "mean_sentence_count_train": round(float(train["sentence_count"].mean()), 1),
        "mean_defined_terms_train": round(float(train["defined_term_count"].mean()), 1),
        "obligation_rate_train": round(float((train["obligation_count"] > 0).mean()), 4),
        "monetary_rate_train": round(float((train["monetary_amount_count"] > 0).mean()), 4),
        "cross_reference_rate_train": round(
            float((train["cross_reference_count"] > 0).mean()), 4
        ),
    }
