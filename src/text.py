"""Contract-excerpt statistics and drafting flags shared by data and inference."""

from __future__ import annotations

import re

WORD_RE = re.compile(r"[A-Za-z0-9$%.,'-]+")
SENTENCE_RE = re.compile(r"[.!?]+")
DEFINED_TERM_RE = re.compile(r"\"([A-Z][^\"]{1,60})\"")
MONEY_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?")
CROSS_REF_RE = re.compile(r"\b(?:Section|Article|Schedule|Exhibit)\s+\d+(?:\.\d+)*")
OBLIGATION_RE = re.compile(
    r"\b(?:shall|must|agrees? to|is required to|may not|will not)\b", re.IGNORECASE
)


def compute_contract_stats(text: str) -> dict:
    sentences = [part for part in SENTENCE_RE.split(text) if part.strip()]
    return {
        "word_count": len(WORD_RE.findall(text)),
        "sentence_count": len(sentences),
        "defined_term_count": len(DEFINED_TERM_RE.findall(text)),
        "obligation_count": len(OBLIGATION_RE.findall(text)),
        "monetary_amount_count": len(MONEY_RE.findall(text)),
        "cross_reference_count": len(CROSS_REF_RE.findall(text)),
    }


def profile_flags(text: str) -> list[str]:
    stats = compute_contract_stats(text)
    flags = []
    if stats["defined_term_count"] >= 3:
        flags.append("multiple defined terms")
    if stats["obligation_count"] >= 4:
        flags.append("dense obligation language")
    if stats["monetary_amount_count"] >= 2:
        flags.append("payment amounts referenced")
    if stats["cross_reference_count"] >= 2:
        flags.append("cross-referenced provisions")
    if stats["word_count"] < 45:
        flags.append("short contract excerpt")
    if stats["word_count"] > 120:
        flags.append("long contract excerpt")
    return flags


def confidence_band(confidence: float, bands) -> str:
    for threshold, label in bands:
        if confidence < threshold:
            return label
    return bands[-1][1]
