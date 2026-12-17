# Data Card — Synthetic Contract Excerpt Corpus

## Summary

`data/contracts.csv` is a deterministic, synthetic corpus of 3,000 contract excerpts across six clause types built for NLP experiments. It contains no real contracts, no client data, no privileged material and no personally identifiable information.

## Generation

```bash
python scripts/build_dataset.py --train-per-clause 400 --test-per-clause 100 --seed 42
```

The generator in `src/generator.py` combines:

- Six clause-specific sentence banks covering confidentiality, termination, indemnification, governing law, payment terms and limitation of liability
- Slot vocabularies for parties, defined terms, notice periods, interest rates, dollar amounts, states, counties and claim descriptions
- Three to four sentences per excerpt, optional shared drafting tails and section numbering
- 3% random label noise across supported clause types
- A shuffled final order with stable `E00000` excerpt IDs

The split is fixed per clause type before shuffling: 2,400 train / 600 test.

## Schema

| Column | Type | Description |
| --- | --- | --- |
| `excerpt_id` | string | `E00000`-style identifier |
| `text` | string | contract excerpt body |
| `word_count` | integer | word-like tokens |
| `sentence_count` | integer | non-empty segments split on `.`, `!`, `?` |
| `defined_term_count` | integer | quoted defined terms such as `"Confidential Information"` |
| `obligation_count` | integer | occurrences of `shall`, `must`, `agrees to`, `is required to`, `may not`, `will not` |
| `monetary_amount_count` | integer | dollar amounts such as `$25,000` |
| `cross_reference_count` | integer | `Section`, `Article`, `Schedule` or `Exhibit` references |
| `clause` | string | one of `confidentiality`, `termination`, `indemnification`, `governing_law`, `payment_terms`, `limitation_of_liability` |
| `split` | string | `train` or `test` |

## Validation

`src/data.py` rejects:

- missing file or missing columns
- splits other than `train` / `test`
- unsupported clause codes
- missing feature values
- blank contract excerpts
- empty train or test partitions
- a split that misses any supported clause type

## Privacy

No real contract, party name, signature, address, account number, client identifier or privileged communication is present. Templates and vocabulary banks were authored for this repository.

## Known biases

- Templates are repetitive and every excerpt follows a similar structure, so messy formatting, exhibits and multi-clause cross-references are absent.
- Clause vocabularies are disjoint and strongly cue the label; real contracts mix clause types and rely heavily on context and defined-term schedules.
- The 3% random noise is uniform; real ambiguity clusters around hybrid clauses and negotiated compromises.
- Numeric signals are clause-dependent by design and are derived from regex heuristics, not lawyer review.
- No governing-law variation beyond U.S. states, no civil-law jurisdictions and no non-English contracts are modelled.

## Appropriate use

Pipeline validation, regression testing, demos and teaching. Not suitable for estimating real contract-review accuracy, and not suitable for legal advice or contract execution decisions.
