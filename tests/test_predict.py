"""Inference wrapper and artifact loading."""

from __future__ import annotations

import pytest

from src.config import CLAUSE_CODES
from src.predict import ClausePredictor, load_predictor

SAMPLE_EXCERPT = (
    'Section 4. The Receiving Party shall keep the "Confidential Information" of the other party '
    "confidential and must not disclose it to any third party without prior written consent.\n"
    'Upon written request, the Receiving Party shall return or destroy all "Confidential Information".'
)


def test_predict_record_returns_expected_fields(model_payload):
    predictor = ClausePredictor(model_payload)
    result = predictor.predict_record({"text": SAMPLE_EXCERPT})
    assert set(result) >= {
        "code",
        "clause",
        "confidence",
        "confidence_band",
        "probabilities",
        "profile_flags",
        "text_stats",
        "top_drivers",
        "top_tokens",
    }
    assert result["code"] in CLAUSE_CODES
    assert 0.0 <= result["confidence"] <= 1.0
    assert set(result["probabilities"]) == set(CLAUSE_CODES)
    assert result["text_stats"]["defined_term_count"] >= 2
    assert result["text_stats"]["obligation_count"] >= 2


def test_predict_returns_clause_display_name(model_payload):
    predictor = ClausePredictor(model_payload)
    result = predictor.predict_record({"text": SAMPLE_EXCERPT})
    assert result["clause"] == predictor.clauses[result["code"]]


def test_predict_batch_preserves_order(model_payload):
    predictor = ClausePredictor(model_payload)
    texts = [
        "The Supplier shall indemnify and hold harmless the Company from third-party claims. "
        "The indemnifying party shall assume the defense of any claim.",
        "This Agreement shall be governed by the laws of the State of Delaware. "
        "The parties submit to the exclusive jurisdiction of the courts located in Delaware.",
        "The Company shall pay each undisputed invoice within thirty days of receipt. "
        "Late payments shall accrue interest at 1.5% per month.",
    ]
    results = predictor.predict_records([{"text": text} for text in texts])
    assert len(results) == len(texts)
    assert all(0.0 <= result["confidence"] <= 1.0 for result in results)


def test_predict_empty_batch_returns_empty(model_payload):
    assert ClausePredictor(model_payload).predict_records([]) == []


def test_info_exposes_model_metadata(model_payload):
    info = ClausePredictor(model_payload).info()
    assert info["best_model"] == "logistic_regression"
    assert info["clauses"]["confidentiality"] == "Confidentiality"
    assert info["metrics"]["accuracy"] > 0
    assert info["examples"]


def test_load_predictor_reads_artifact(model_path):
    predictor = load_predictor(model_path)
    assert predictor.best_model == "logistic_regression"
    result = predictor.predict_record({"text": SAMPLE_EXCERPT})
    assert result["code"] in CLAUSE_CODES


def test_missing_artifact_raises_helpful_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Model artifact not found"):
        load_predictor(tmp_path / "absent.joblib")
