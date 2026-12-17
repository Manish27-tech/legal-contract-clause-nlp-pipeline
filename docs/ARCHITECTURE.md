# Architecture

## Flow

```text
scripts/build_dataset.py
        │
        ▼
data/contracts.csv ──► src/data.py ──► train / test split
                                            │        │
                                            │        └── holdout (used once)
                                            ▼
                                     src/features.py
                       word TF-IDF + 6 contract-excerpt signals
                                            │
                                            ▼
                                      src/models.py
                       CV over 4 classifiers, select by macro F1
                                            │
                                            ▼
                                      src/train.py
                 final fit ──► evaluation ──► importance ──► artifacts
                                            │
                       ┌────────────────────┼────────────────────┐
                       ▼                    ▼                    ▼
                 joblib payload       JSON reports        PNG figures
                       │
                       ▼
                 src/predict.py ──► src/api.py ──► web/
```

## Modules

| Module | Responsibility |
| --- | --- |
| `src/config.py` | Paths, seed, clause registry, schema, feature groups, confidence bands |
| `src/text.py` | Contract-excerpt statistics, drafting profile flags and confidence banding |
| `src/generator.py` | Deterministic clause-specific synthetic contract corpus with label noise |
| `src/data.py` | CSV loading, validation and dataset summaries |
| `src/features.py` | Word TF-IDF pipeline and numeric preprocessing |
| `src/models.py` | Candidate estimators, CV scoring and model selection |
| `src/evaluate.py` | Multiclass metrics and report figures |
| `src/explain.py` | Permutation importance and word-level evidence |
| `src/train.py` | Orchestration, artifact and report export |
| `src/predict.py` | Artifact loading and inference |
| `src/schemas.py` | Pydantic request/response contracts |
| `src/api.py` | FastAPI routes and static UI mount |
| `src/__main__.py` | CLI: `info`, `predict`, `serve` |

## Data contract

Rows must contain `text`, six contract-excerpt features, a supported `clause` code and `split ∈ {train, test}`. Loading fails on missing columns, unknown splits, unsupported codes, missing feature values, blank excerpts or a split that lacks any clause type. No preprocessing state is learned before the train/test split.

## Feature design

- **Content block:** word TF-IDF, 1–2 grams, lowercase, unicode accent stripping, sublinear TF, up to 6,000 features. Captures clause-specific legal vocabulary and drafting phrases.
- **Drafting block:** `word_count`, `sentence_count`, `cross_reference_count`. Median-imputed and standardized inside the pipeline.
- **Legal block:** `defined_term_count`, `obligation_count`, `monetary_amount_count`. Median-imputed and standardized.
- **Text-only baseline:** multinomial Naive Bayes uses word TF-IDF only, because its likelihood model expects non-negative features.

Word n-grams carry most of the synthetic signal because the generator assigns distinct clause vocabularies to each class. Numeric blocks also reflect clause-specific drafting patterns, such as quoted defined terms in confidentiality clauses, dollar amounts in payment terms and section references in termination provisions.

## Model selection

Stratified 3-fold CV on the training split, shared folds, six scoring functions. Selection is by mean macro F1 because all six clause types matter equally and support is roughly balanced. ROC AUC OVR and log loss act as secondary checks.

The holdout split is scored once after selection. Metrics, confusion matrix, importances and evidence come from that single pass.

## Inference contract

`ClausePredictor` recomputes contract statistics from raw text, assembles the model frame, runs `predict_proba`, and returns the full probability distribution sorted descending, plus confidence band, drafting flags and weighted word evidence for the winning clause. Positive token weights support the predicted clause; negative weights oppose it.

## Failure behaviour

- Missing artifact: startup returns an app whose `/api/health` responds `503` with a training hint.
- Empty, missing or oversized text: rejected by Pydantic (`422`).
- Batch size outside 1–16: rejected by Pydantic (`422`).
- Missing model file: `FileNotFoundError` with the expected path.

## Determinism

Generator, split, CV folds, estimators and permutation importance use seed `42`. Rebuilding and retraining reproduces the committed metrics on the same scikit-learn major version. CI retrains from scratch to catch drift.
