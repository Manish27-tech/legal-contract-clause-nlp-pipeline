"""Contract statistics, drafting flags and confidence bands."""

from __future__ import annotations

from src.config import CONFIDENCE_BANDS
from src.text import compute_contract_stats, confidence_band, profile_flags


def test_stats_count_words_sentences_and_cross_references():
    stats = compute_contract_stats(
        "Section 4. The Receiving Party shall keep information confidential. "
        "This obligation survives termination for five years."
    )
    assert stats["word_count"] >= 12
    assert stats["sentence_count"] == 3
    assert stats["cross_reference_count"] == 1
    assert stats["obligation_count"] == 1


def test_stats_count_defined_terms_obligations_and_money():
    stats = compute_contract_stats(
        'The Supplier shall protect "Confidential Information" and must pay $5,000 within thirty days. '
        'The "Receiving Party" agrees to return "Trade Secrets" upon request.'
    )
    assert stats["defined_term_count"] == 3
    assert stats["obligation_count"] >= 3
    assert stats["monetary_amount_count"] == 1


def test_missing_legal_markers_default_to_zero():
    stats = compute_contract_stats("This exhibit describes the general commercial background.")
    assert stats["defined_term_count"] == 0
    assert stats["obligation_count"] == 0
    assert stats["monetary_amount_count"] == 0
    assert stats["cross_reference_count"] == 0


def test_profile_flags_describe_contract_shape():
    flags = profile_flags(
        'The Supplier shall protect "Confidential Information", "Proprietary Information" and '
        '"Trade Secrets" and must pay $5,000 and $10,000 under Section 2 and Section 3. '
        "The Receiving Party shall return the materials and agrees to certify compliance."
    )
    assert "multiple defined terms" in flags
    assert "dense obligation language" in flags
    assert "payment amounts referenced" in flags
    assert "cross-referenced provisions" in flags


def test_profile_flags_warn_about_short_excerpt():
    assert "short contract excerpt" in profile_flags("The parties agree to cooperate.")


def test_confidence_bands_map_boundaries():
    assert confidence_band(0.49, CONFIDENCE_BANDS) == "low"
    assert confidence_band(0.50, CONFIDENCE_BANDS) == "moderate"
    assert confidence_band(0.70, CONFIDENCE_BANDS) == "high"
    assert confidence_band(0.90, CONFIDENCE_BANDS) == "very high"
