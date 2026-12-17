"""Deterministic synthetic contract excerpts for clause classification."""

from __future__ import annotations

import random

from .config import CLAUSES, TARGET, TEXT_COLUMN
from .text import compute_contract_stats

BANKS = {
    "confidentiality": {
        "terms": ["Confidential Information", "Proprietary Information", "Trade Secrets", "Customer Data"],
        "parties": ["Receiving Party", "Disclosing Party", "Supplier", "Company"],
        "periods": ["three", "five", "seven"],
        "sentences": [
            'The {party} shall keep the "{term}" of the other party confidential and must not disclose it to any third party without prior written consent.',
            'The "Receiving Party" agrees to protect "{term}" using at least reasonable care and shall restrict access to employees and advisers with a need to know.',
            'Upon written request, the Receiving Party shall return or destroy all "{term}" and certify compliance in writing.',
            'These confidentiality obligations survive termination of this Agreement for a period of {period} years.',
            'The Receiving Party may disclose "{term}" only to its affiliates and contractors bound by written obligations of confidentiality.',
            'A breach of this Section may cause irreparable harm, and the Disclosing Party shall be entitled to seek injunctive relief.',
        ],
        "section": (1, 12),
    },
    "termination": {
        "parties": ["Company", "Supplier", "Vendor", "Customer"],
        "periods": ["thirty", "sixty", "ninety"],
        "sentences": [
            "Either party may terminate this Agreement upon {period} days' prior written notice to the other party.",
            "The {party} may terminate this Agreement immediately upon a material breach that remains uncured for thirty days after written notice.",
            "Upon termination, all outstanding payment obligations shall become immediately due and payable.",
            "Sections concerning confidentiality, indemnification and limitation of liability survive termination of this Agreement.",
            "The parties may terminate this Agreement by mutual written agreement effective on the date specified in the termination notice.",
            "If the {party} becomes insolvent or ceases operations, the other party may terminate this Agreement without further obligation.",
        ],
        "section": (13, 22),
    },
    "indemnification": {
        "parties": ["Supplier", "Company", "Vendor", "Licensee"],
        "claims": ["third-party claims", "claims, damages and losses", "demands and liabilities", "actions and expenses"],
        "sentences": [
            "The {party} shall indemnify, defend and hold harmless the other party from and against any {claim} arising out of the indemnifying party's performance under this Agreement.",
            "The indemnifying party shall promptly assume the defense of any {claim} with counsel reasonably acceptable to the indemnified party.",
            "This indemnity shall not apply to claims resulting from the indemnified party's own negligence or willful misconduct.",
            "The {party} agrees to reimburse reasonable legal costs and expenses incurred in connection with any covered {claim}.",
            "The indemnified party shall promptly notify the indemnifying party of any {claim} and cooperate in the defense.",
            "The obligations in this Section shall survive termination and remain in full force until all applicable claims are resolved.",
        ],
        "section": (23, 32),
    },
    "governing_law": {
        "states": ["Delaware", "California", "New York", "Texas", "Illinois"],
        "counties": ["New Castle County", "Santa Clara County", "New York County", "Travis County"],
        "sentences": [
            "This Agreement shall be governed by and construed in accordance with the laws of the State of {state}, without regard to conflict of law principles.",
            "The parties submit to the exclusive jurisdiction of the state and federal courts located in {county}, {state}.",
            "Any dispute arising out of or relating to this Agreement shall be resolved in the courts of {state}.",
            "The United Nations Convention on Contracts for the International Sale of Goods shall not apply to this Agreement.",
            "Each party consents to service of process by registered mail at the address specified in this Agreement.",
            "The parties irrevocably waive any objection to venue in the courts of {state}.",
        ],
        "section": (33, 40),
    },
    "payment_terms": {
        "periods": ["fifteen", "thirty", "forty-five", "sixty"],
        "rates": ["1.0", "1.5", "2.0"],
        "amounts": ["$5,000", "$12,500", "$25,000", "$50,000", "$100,000"],
        "sentences": [
            "The Company shall pay each undisputed invoice within {period} days of receipt.",
            "Late payments shall accrue interest at {rate}% per month or the maximum rate permitted by law.",
            "All amounts are stated in U.S. dollars and are exclusive of applicable taxes.",
            "The Supplier shall issue invoices monthly, and payment shall be made by wire transfer to the account specified in Schedule 1.",
            "The Company may withhold payment of any disputed amount pending resolution, provided it pays all undisputed amounts when due.",
            "A deposit of {amount} shall be due upon execution, with the remaining balance payable in accordance with the payment schedule.",
        ],
        "section": (41, 50),
    },
    "limitation_of_liability": {
        "periods": ["six", "twelve", "eighteen", "twenty-four"],
        "amounts": ["$50,000", "$100,000", "$250,000", "$500,000"],
        "sentences": [
            "In no event shall either party be liable for indirect, incidental, special, consequential or punitive damages.",
            "The total aggregate liability of each party under this Agreement shall not exceed the amounts paid or payable during the {period} months preceding the claim.",
            "Nothing in this Section shall limit liability for gross negligence, willful misconduct, fraud or death or personal injury.",
            "The limitations in this Section apply regardless of the theory of liability, whether in contract, tort or otherwise.",
            "The parties acknowledge that these limitations reflect the allocation of risk and are an essential basis of the bargain.",
            "The aggregate liability cap shall not exceed {amount}, except for claims excluded under this Section.",
        ],
        "section": (51, 60),
    },
}

TAILS = [
    "Capitalized terms used but not defined in this Section have the meanings given elsewhere in this Agreement.",
    "The parties acknowledge that this provision is reasonable and enforceable in light of the commercial relationship.",
    "This Section shall be interpreted to give effect to its stated purpose without limiting any other provision.",
]
NOISE_RATE = 0.03


def _excerpt(rng: random.Random, clause: str) -> str:
    bank = BANKS[clause]
    sentences = rng.sample(bank["sentences"], rng.randint(3, 4))
    values = {
        "party": rng.choice(bank.get("parties", ["Company"])),
        "term": rng.choice(bank.get("terms", ["Confidential Information"])),
        "period": rng.choice(bank.get("periods", ["thirty"])),
        "rate": rng.choice(bank.get("rates", ["1.5"])),
        "amount": rng.choice(bank.get("amounts", ["$50,000"])),
        "claim": rng.choice(bank.get("claims", ["third-party claims"])),
        "state": rng.choice(bank.get("states", ["Delaware"])),
        "county": rng.choice(bank.get("counties", ["New Castle County"])),
    }
    section = rng.randint(*bank["section"])
    lines = [f"Section {section}. {sentences[0].format(**values)}"]
    for sentence in sentences[1:]:
        lines.append(sentence.format(**values))
    if rng.random() < 0.35:
        lines.append(rng.choice(TAILS))
    return "\n".join(lines)


def _row(rng: random.Random, clause: str, index: int) -> dict:
    text = _excerpt(rng, clause)
    label = clause
    if rng.random() < NOISE_RATE:
        label = rng.choice([candidate for candidate in CLAUSES if candidate != clause])
    row = {"excerpt_id": f"E{index:05d}", TEXT_COLUMN: text}
    row.update(compute_contract_stats(text))
    row[TARGET] = label
    return row


def build_dataset(
    train_per_clause: int = 400,
    test_per_clause: int = 100,
    seed: int = 42,
) -> list[dict]:
    rng = random.Random(seed)
    rows: list[dict] = []
    for clause in CLAUSES:
        for _ in range(train_per_clause):
            row = _row(rng, clause, len(rows))
            row["split"] = "train"
            rows.append(row)
        for _ in range(test_per_clause):
            row = _row(rng, clause, len(rows))
            row["split"] = "test"
            rows.append(row)
    rng.shuffle(rows)
    for index, row in enumerate(rows):
        row["excerpt_id"] = f"E{index:05d}"
    return rows


def label_counts(rows: list[dict], split: str | None = None) -> dict[str, int]:
    selected = [row for row in rows if split is None or row["split"] == split]
    return {
        CLAUSES[code]: sum(row[TARGET] == code for row in selected)
        for code in CLAUSES
    }
