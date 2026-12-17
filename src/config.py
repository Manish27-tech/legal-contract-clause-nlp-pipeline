"""Project paths and legal contract clause settings."""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
REPORTS_DIR = ROOT_DIR / "reports"
DATA_DIR = ROOT_DIR / "data"
WEB_DIR = ROOT_DIR / "web"
MODEL_PATH = ARTIFACTS_DIR / "model.joblib"
METADATA_PATH = ARTIFACTS_DIR / "metadata.json"
DATASET_PATH = DATA_DIR / "contracts.csv"

RANDOM_STATE = 42
DEFAULT_CV_FOLDS = 3

TARGET = "clause"
TEXT_COLUMN = "text"
CLAUSES = {
    "confidentiality": "Confidentiality",
    "termination": "Termination",
    "indemnification": "Indemnification",
    "governing_law": "Governing Law",
    "payment_terms": "Payment Terms",
    "limitation_of_liability": "Limitation of Liability",
}
CLAUSE_CODES = list(CLAUSES)

STAT_FEATURES = [
    "word_count",
    "sentence_count",
    "defined_term_count",
    "obligation_count",
    "monetary_amount_count",
    "cross_reference_count",
]
FEATURE_NAMES = [TEXT_COLUMN] + STAT_FEATURES
FEATURE_GROUPS = {
    "content": [TEXT_COLUMN],
    "drafting": ["word_count", "sentence_count", "cross_reference_count"],
    "legal": ["defined_term_count", "obligation_count", "monetary_amount_count"],
}

CONFIDENCE_BANDS = (
    (0.50, "low"),
    (0.70, "moderate"),
    (0.90, "high"),
    (1.01, "very high"),
)
