"""FastAPI contract clause classification endpoints."""

from __future__ import annotations

from src.config import CLAUSE_CODES

EXCERPT_TEXT = (
    "The Supplier shall indemnify, defend and hold harmless the Company from and against any "
    "third-party claims arising out of the Supplier's performance under this Agreement.\n"
    "The indemnifying party shall promptly assume the defense of any claim with counsel "
    "reasonably acceptable to the indemnified party."
)


def test_health_reports_model(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["model"] == "logistic_regression"


def test_clauses_endpoint_lists_six_clauses(client):
    payload = client.get("/api/clauses").json()
    assert len(payload["clauses"]) == 6
    assert payload["clauses"]["confidentiality"] == "Confidentiality"


def test_model_endpoint_returns_metadata(client):
    payload = client.get("/api/model").json()
    for key in (
        "best_model",
        "metrics",
        "group_importance",
        "feature_importance",
        "examples",
        "clauses",
    ):
        assert key in payload
    assert payload["metrics"]["accuracy"] > 0


def test_examples_endpoint_returns_reference_contracts(client):
    payload = client.get("/api/examples").json()
    assert len(payload["examples"]) >= 3
    assert all("profile" in example for example in payload["examples"])


def test_predict_endpoint_returns_clause(client):
    response = client.post("/api/predict", json={"text": EXCERPT_TEXT})
    assert response.status_code == 200
    payload = response.json()
    assert payload["code"] in CLAUSE_CODES
    assert payload["clause"]
    assert 0.0 <= payload["confidence"] <= 1.0
    assert isinstance(payload["probabilities"], dict)
    assert isinstance(payload["profile_flags"], list)
    assert isinstance(payload["top_tokens"], list)
    assert payload["text_stats"]["word_count"] > 0


def test_batch_endpoint_scores_multiple_contracts(client):
    response = client.post(
        "/api/predict/batch",
        json={
            "texts": [
                {"text": "The Company shall pay each undisputed invoice within thirty days of receipt."},
                {"text": "Either party may terminate this Agreement upon thirty days' prior written notice."},
            ]
        },
    )
    assert response.status_code == 200
    assert len(response.json()["predictions"]) == 2


def test_predict_rejects_blank_text(client):
    assert client.post("/api/predict", json={"text": ""}).status_code == 422


def test_predict_rejects_missing_text(client):
    assert client.post("/api/predict", json={}).status_code == 422


def test_batch_rejects_empty_list(client):
    assert client.post("/api/predict/batch", json={"texts": []}).status_code == 422


def test_index_serves_interface(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Clause / Compass" in response.text
