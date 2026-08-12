# Medical Expense Risk Modeling

Quantifying how smoking and obesity compound — not add — to drive medical insurance cost, to support more accurate underwriting.

**Henao Intelligence** | Data Quality & Data Science Case Study

---

## Executive Summary

A health insurer's expected medical cost per applicant is not well
explained by adding up risk factors one at a time. This case study shows
that smoking and obesity **compound**: policyholders who are both smokers
and clinically obese average **US$41,558**/year in medical expenses, versus
**US$9,839** for everyone else — a gap more than 4x larger than either risk
factor explains alone. A small, hypothesis-driven feature set built around
that finding explains **90.2%** of expense variance on held-out data
(R²=0.9022), beating both a naive linear model (R²=0.8069) and a 300-tree
Random Forest given the same raw fields (R²=0.8983).

Full narrative: [`docs/executive-summary.md`](docs/executive-summary.md) and [`docs/case-study.md`](docs/case-study.md).

## Business Context

This project represents the underwriting/actuarial analytics function of a
health insurer, translating applicant attributes (age, BMI, smoking status,
dependents, region) into an expected annual medical cost that informs
premium-setting. Details: [`docs/business-context.md`](docs/business-context.md).

## Business Problem

Pricing built on the naive assumption that risk factors add up
under-prices the highest-risk segment of the book and cross-subsidizes it
with premium collected from lower-risk policyholders. Separately, the
source data contained integrity issues — a mislabeled risk flag, an
unreliable derived field, a duplicate record — that would have propagated
silently into any pricing logic built directly on the raw table.

## Objectives

**Business** — understand which attributes drive medical cost and whether the source data can be trusted to build pricing logic on.
**Analytical** — quantify the individual and combined effect of smoking and obesity; compare a domain-informed model against a naive baseline and a nonlinear benchmark.
**Technical** — a schema-validated, tested, reproducible pipeline from raw file to trained, evaluated model.

## Data Landscape

1,338 policyholder records, 8 raw columns, no missing values, US-only,
cross-sectional. **Observed data** (real, not synthetic) — see
[`data/README.md`](data/README.md) for the full data dictionary,
provenance and known limitations, including how the source file (delivered
as `insurance.csv`) turned out to actually be a ZIP archive.

## Architecture

```text
INGESTION -> DATA QUALITY VALIDATION -> CLEANING / FEATURE ENGINEERING -> ANALYTICS -> MODELING
```

Each stage is an independently tested Python module, orchestrated by
`run_pipeline.py`. Full diagrams and a documented (not implemented)
production future-state: [`docs/architecture.md`](docs/architecture.md).

## Methodology

A four-dimension data quality assessment (completeness, uniqueness,
validity, consistency) directly informed the cleaning and feature
engineering decisions — this is not two disconnected exercises. Four models
(mean baseline, linear on raw features, linear on engineered features,
Random Forest) are compared on an identical held-out split. Full
walkthrough: [`docs/methodology.md`](docs/methodology.md).

## Key Findings

| # | Finding | Type |
|---|---|---|
| 1 | 1 duplicate policyholder record found and removed | Data Quality |
| 2 | `discount_eligibility` renamed to `smoker` — it statistically behaves as a smoking flag, not a discount flag (US$8,441 vs US$32,050 mean expense by group) | Data Quality |
| 3 | `premium` excluded from modeling — its ratio to `expenses` takes 3 undocumented values across the dataset | Data Quality |
| 4 | Obese + smoker policyholders average US$41,558/year vs US$9,839 for everyone else | Data Science |
| 5 | A 4-feature domain-informed linear model (R²=0.9022) beats both a naive linear model (R²=0.8069) and a Random Forest (R²=0.8983) | Data Science |

All figures are **Observed Results**, reproducible via `python run_pipeline.py` (`reports/model_metrics.json`, `reports/data_quality_report.json`). Full findings: [`docs/case-study.md`](docs/case-study.md#08--findings).

## Business Impact

**Estimated impact** (no real premium/loss data was available to quantify in dollars): more accurate pricing of the highest-risk segment reduces implicit cross-subsidy from lower-risk policyholders. Details: [`docs/case-study.md`](docs/case-study.md#09--business-impact).

## Dashboard

Four figures, each answering a specific business question, generated to `reports/figures/`:

- `expenses_distribution.png` — how skewed is cost across the book?
- `correlation_heatmap.png` — which factors move together with expense?
- `expenses_by_smoker.png` — does smoking status alone separate cost tiers?
- `age_vs_expenses_by_smoker.png` — does the age-cost relationship differ by smoking status?

## Technical Implementation

```text
Prediccion_Gastos_Medicos/
├── run_pipeline.py            # single entrypoint
├── src/
│   ├── config.py
│   ├── ingestion/load_data.py
│   ├── validation/data_quality.py
│   ├── preprocessing/clean_transform.py
│   ├── analytics/eda.py
│   └── models/train.py
├── tests/                     # pytest — 18 tests across data quality, preprocessing, modeling
├── data/{raw,processed}/
├── reports/{figures/}         # generated JSON reports + PNG figures
├── models/                    # generated model artifacts (not committed)
├── docs/                      # full case study documentation
└── legacy/                    # original Colab prototype script, kept for traceability
```

## Technology Stack

```text
Data Layer      CSV
Analytics       Python, pandas, NumPy
Machine Learning scikit-learn, statsmodels
Visualization   matplotlib, seaborn
Engineering     pytest, joblib, Git
```

## Limitations

- Cross-sectional snapshot, no date field — no trend/seasonality analysis possible.
- No claim-level or diagnosis-level detail.
- `premium` excluded rather than repaired — its business rule could not be recovered from the data alone.
- No hyperparameter tuning or k-fold cross-validation (single fixed train/test split, `random_state=42`).
- Demonstrative analytical exercise, not a deployed underwriting system.

Full limitations: [`docs/case-study.md`](docs/case-study.md#13--limitations).

## Production Evolution

```text
PROTOTYPE -> VALIDATION -> MVP -> PRODUCTION PIPELINE -> MONITORING -> GOVERNANCE -> SCALABLE DATA PLATFORM
```

Details: [`docs/case-study.md`](docs/case-study.md#14--production-evolution).

## Key Takeaways

1. Smoking and obesity compound (>4x cost gap) — no additive model would predict this, and it is enforced by an automated regression test.
2. A small, hypothesis-driven feature set beat both a naive linear model and a heavier nonlinear model — domain knowledge, not model complexity, was the lever.
3. Data quality issues were present in a dataset that looked clean at a glance (zero nulls, zero out-of-range values) — only a consistency check caught the unreliable `premium` field.
4. The full chain — profile, let evidence drive cleaning/feature decisions, validate against a baseline — is the demonstrated capability, not any single model.
5. The path to a production pricing input is explicitly scoped and none of it is claimed as already built.

## Project Structure

See [Technical Implementation](#technical-implementation) above.

## How to Run

```bash
pip install -r requirements.txt
python run_pipeline.py
```

This runs all five stages end-to-end and writes:
- `reports/data_quality_report.json`, `reports/eda_summary.json`, `reports/model_metrics.json`
- `reports/figures/*.png`
- `data/processed/insurance_clean.csv`
- `models/*.joblib`, `models/ols_summary_engineered_features.txt`

### Tests

```bash
pytest tests/ -v
```

18 tests cover data quality checks, schema validation, cleaning/feature
engineering correctness, and model evaluation (including a regression test
that the case study's central claim — engineered features beat raw
features — continues to hold).

## Author / Henao Intelligence

Case study prepared as part of the Henao Intelligence data & AI portfolio.
See [`CLAUDE.md`](CLAUDE.md) for the documentation and case-study
standard this project follows.
