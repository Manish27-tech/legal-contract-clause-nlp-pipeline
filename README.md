# Legal Contract Clause NLP Pipeline

An end-to-end, CPU-friendly NLP pipeline that classifies contract excerpts into **six clause types**: Confidentiality, Termination, Indemnification, Governing Law, Payment Terms and Limitation of Liability. It combines word TF-IDF with contract-drafting signals (defined terms, obligations, monetary amounts, cross-references), compares four classifiers under stratified cross-validation, evaluates once on a holdout split, explains predictions with permutation importance and word-level evidence, and ships with a FastAPI service, browser UI, tests, CI and documentation.

This is a new portfolio project distinct from my earlier NLP work on news topics, movie sentiment, support intents, phishing email, toxic comments, language identification, resume role classification and medical specialty routing. Here the task is **multi-class legal clause classification** from contract excerpts plus drafting signals.

> **Synthetic benchmark.** Contract excerpts are generated from clause-specific templates with controlled label noise. Metrics validate pipeline mechanics, leakage control and reproducibility. They do not measure legal review accuracy and must not be used as legal advice.

## Highlights

- Six-class clause classification: `confidentiality`, `termination`, `indemnification`, `governing_law`, `payment_terms`, `limitation_of_liability`
- Word TF-IDF (1–2 grams, sublinear) plus six drafting signals: word count, sentence count, defined terms, obligations, monetary amounts and cross-references
- Logistic regression, calibrated linear SVM, SGD log-loss and multinomial Naive Bayes
- 3-fold stratified CV scored on accuracy, balanced accuracy, macro/weighted F1, ROC AUC OVR and log loss
- Holdout evaluation with a 6×6 confusion matrix and per-clause quality chart
- Permutation importance by input and by group (`content`, `drafting`, `legal`)
- Per-prediction word cues with supports/opposes direction, drafting flags and confidence bands
- FastAPI JSON API, batch endpoint and dependency-free browser UI ("Clause / Compass")
- Deterministic dataset builder, committed model artifact, 65 pytest tests and GitHub Actions CI
- MIT licensed

## Results (synthetic holdout, 600 contract excerpts)

Model selection uses mean cross-validated macro F1. Three candidates tied at **0.9679**; `logistic_regression` was selected as the first entry in the registry and offered strong calibration and direct word-level interpretability.

| Metric | Value |
| --- | --- |
| Accuracy | 0.9750 |
| Balanced accuracy | 0.9751 |
| Macro F1 | 0.9749 |
| Weighted F1 | 0.9751 |
| ROC AUC (OVR) | 0.9858 |
| Log loss | 0.1745 |

Per-clause holdout quality:

| Clause | Precision | Recall | F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| Confidentiality | 0.9800 | 0.9899 | 0.9849 | 99 |
| Termination | 0.9700 | 0.9798 | 0.9749 | 99 |
| Indemnification | 0.9900 | 0.9519 | 0.9706 | 104 |
| Governing Law | 0.9900 | 0.9802 | 0.9851 | 101 |
| Payment Terms | 0.9900 | 0.9900 | 0.9900 | 100 |
| Limitation of Liability | 0.9300 | 0.9588 | 0.9442 | 97 |

Cross-validation (3 folds, mean scores):

| Model | Accuracy | Macro F1 | ROC AUC | Log loss |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression | 0.9679 | 0.9679 | 0.9796 | 0.2336 |
| Linear SVM (calibrated) | 0.9679 | 0.9679 | 0.9802 | 0.2047 |
| SGD log-loss | 0.9658 | 0.9659 | 0.9786 | 0.5389 |
| Multinomial NB (text only) | 0.9679 | 0.9679 | 0.9802 | 0.9365 |

Permutation importance assigns **91.1%** of positive macro-F1 importance to legal `content` (`text`), **8.95%** to `legal` tabular signals and **0.0%** to `drafting` signals. Among numeric inputs, defined-term count contributes most (0.0710), followed by obligation count (0.0012); the other four numeric inputs receive zero positive importance in this run. The text vocabulary remains dominant because clause-specific legal terms are highly distinctive in synthetic excerpts.

The 15 holdout errors are spread across pairs; the largest is Indemnification observed as Limitation of Liability (3 excerpts), followed by Limitation of Liability as Termination (2). Per-clause recall ranges from 0.952 (Indemnification) to 0.990 (Payment Terms).

### Figures

| Confusion matrix | Per-clause quality |
| --- | --- |
| ![Confusion matrix](reports/confusion_matrix.png) | ![Per-clause metrics](reports/class_metrics.png) |

| Model comparison | Balanced corpus |
| --- | --- |
| ![CV comparison](reports/cv_comparison.png) | ![Clause support](reports/clause_support.png) |

| Signal groups |
| --- |
| ![Group importance](reports/group_importance.png) |

## Dataset

Rebuild the committed CSV deterministically:

```bash
python scripts/build_dataset.py
```

- 3,000 contract excerpts: 2,400 train / 600 test
- 400 train + 100 test excerpts generated per clause type before label noise
- Clause-specific sentence banks with party, defined-term, notice-period, rate, amount, state and claim slots
- Three to four sentences per excerpt with optional shared drafting tails and section numbering
- 3% random label flips to another supported clause type
- Final shuffle with stable `E00000`-style excerpt IDs

Columns: `excerpt_id`, `text`, `word_count`, `sentence_count`, `defined_term_count`, `obligation_count`, `monetary_amount_count`, `cross_reference_count`, `clause`, `split`.

Only the training split is used for cross-validation and model selection. The holdout split is scored once with the selected estimator.

## Pipeline

1. **Generate** a balanced, deterministic contract excerpt stream (`src/generator.py`).
2. **Validate** schema, supported clause codes, split integrity, clause coverage, feature completeness and non-empty text (`src/data.py`).
3. **Preprocess** text with word TF-IDF and median-impute, standardize numeric drafting signals (`src/features.py`).
4. **Compare** four classifiers with 3-fold stratified CV (`src/models.py`).
5. **Select** the best mean macro F1 and refit on the full training split.
6. **Evaluate** once on holdout; export metrics, confusion matrix, per-clause chart, CV comparison and corpus chart (`src/evaluate.py`).
7. **Explain** with permutation importance and linear word-level cues (`src/explain.py`).
8. **Serve** the artifact with FastAPI and the browser UI (`src/api.py`, `web/`).

## Quickstart

```bash
python -m pip install -r requirements.txt
python scripts/build_dataset.py
python -m src.train --cv-folds 3
python -m pytest
python -m ruff check src tests scripts
```

Serve the app:

```bash
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The committed `artifacts/model.joblib` and `artifacts/metadata.json` let the API start without retraining.

CLI examples:

```bash
python scripts/predict_example.py
python scripts/predict_example.py --file examples/termination_excerpt.json
python -m src predict --text "The Supplier shall indemnify the Company against third-party claims."
python -m src info
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Liveness and model name |
| `GET` | `/api/clauses` | Supported clause codes and names |
| `GET` | `/api/examples` | One reference holdout excerpt per clause type |
| `GET` | `/api/model` | Metadata, metrics, importances and examples |
| `POST` | `/api/predict` | Classify one contract excerpt |
| `POST` | `/api/predict/batch` | Classify 1–16 contract excerpts |
| `GET` | `/` | Browser interface |

```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Section 4. The Receiving Party shall keep the \"Confidential Information\" of the other party confidential."}'
```

Response (abridged):

```json
{
  "code": "confidentiality",
  "clause": "Confidentiality",
  "confidence": 0.99,
  "confidence_band": "very high",
  "probabilities": {"confidentiality": 0.99},
  "profile_flags": ["multiple defined terms", "dense obligation language"],
  "text_stats": {"word_count": 48, "sentence_count": 3, "defined_term_count": 3, "obligation_count": 4, "monetary_amount_count": 0, "cross_reference_count": 1},
  "top_drivers": [{"feature": "text", "group": "content", "importance": 0.7341}],
  "top_tokens": [{"token": "confidential", "weight": 0.4, "direction": "supports"}]
}
```

The live model returns the full probability distribution and evidence lists.

## Project Structure

```text
.
├── .github/workflows/ci.yml    # lint, dataset rebuild, tests, train, readiness
├── artifacts/                  # committed model.joblib + metadata.json
├── data/contracts.csv          # committed synthetic dataset
├── docs/                       # architecture, model card, data card, API guide
├── examples/                   # Confidentiality, Termination and Payment Terms payloads
├── reports/                    # metrics, JSON summaries and generated figures
├── scripts/                    # dataset build, readiness, example scoring
├── src/                        # config, generator, features, models, train, API
├── tests/                      # 65-test pytest suite
├── web/                        # browser interface
├── Dockerfile
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Docker

```bash
docker build -t clause-compass .
docker run --rm -p 8000:8000 clause-compass
```

The image rebuilds the dataset, trains the reference pipeline and serves the API with a health check.

## Engineering Notes

- **Determinism:** fixed seed, fixed split, fixed random states for CV, estimators and permutation importance.
- **Leakage control:** TF-IDF, imputer and scaler live inside the scikit-learn pipeline and are fitted inside each CV fold.
- **Model selection:** cross-validated macro F1; ROC AUC and log loss are reported as secondary checks. Holdout is untouched until final evaluation.
- **Serialization:** one joblib payload stores the model, clause registry, metrics, importances, confidence bands and UI examples.
- **Tests:** 65 tests cover configuration, generator determinism, validation, features, model registry, metrics, explanations, inference, API contracts and training orchestration.
- **Lint and CI:** ruff (`E`, `F`, `I`, `B`) and GitHub Actions on Python 3.11.
- **Offline:** no network or external corpus is required.

## Limitations

- Template-generated excerpts are repetitive and far cleaner than real contracts with definitions, schedules, cross-references and multi-clause hybrids.
- Clause labels are mutually exclusive; real excerpts often contain several clause types at once or combine obligations with liability caps.
- Clause vocabulary is strongly type-specific, so results overstate separability compared with real legal drafting.
- Random uniform label noise does not represent ambiguous drafting or negotiated compromises.
- Numeric features carry little independent signal beyond defined-term count because the synthetic text already encodes the clause type.
- Six clause types only; no jurisdiction-specific enforceability analysis, risk scoring, redlining or contract review.
- **Not legal advice.** Do not use predicted clauses to interpret, enforce, draft or dispute a contract.

## Ethical Use

Legal analysis is a high-stakes domain. This project is a synthetic benchmark and portfolio demonstration only. It has not been validated for legal accuracy, jurisdictional fitness, confidentiality controls or professional-responsibility requirements. Any real-world deployment would require qualified attorney oversight, representative licensed data, privilege and security controls, bias audits and legal review.

## License

MIT. See [LICENSE](LICENSE).
