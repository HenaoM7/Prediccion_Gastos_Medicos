# Case Study — Medical Expense Risk Modeling

**Henao Intelligence** | Data Science & Data Quality | Level 2→4 (Business Prototype → Professional Case Study)

## 01 — Executive Summary

See [`executive-summary.md`](executive-summary.md) for the standalone version. In short: smoking and obesity compound rather than add (a combined-risk group averaging **US$41,558**/year vs **US$9,839** for everyone else), and a small feature set built around that finding explains 90.2% of expense variance on held-out data — beating both a naive linear model and a Random Forest benchmark.

## 02 — Business Context

See [`business-context.md`](business-context.md) for the full write-up. This case study represents the underwriting/actuarial analytics function of a health insurer, estimating expected annual medical expense per applicant to support premium-setting.

## 03 — Business Challenge

Underwriting decisions built on raw applicant fields, added up naively, misprice the highest-risk segment of the book — because the real cost drivers (smoking, obesity) interact rather than add. Left uninvestigated, this means chronic under-pricing of the costliest ~10% of applicants and cross-subsidization from lower-risk policyholders. Separately, the source data itself contained integrity issues (a mislabeled risk flag, an unreliable premium field, a duplicate record) that would have propagated silently into any pricing model built directly on the raw table.

## 04 — Objectives

**Business objectives**
- Understand which applicant attributes actually drive medical cost, and how strongly.
- Determine whether the source data is reliable enough to build pricing logic on.

**Analytical objectives**
- Quantify the individual and combined effect of smoking and obesity on expenses.
- Compare a domain-informed model against both a naive linear model and a nonlinear benchmark.

**Technical objectives**
- Build a schema-validated, tested, reproducible pipeline from raw file to trained model.
- Make every cleaning decision traceable to a specific data quality finding.

## 05 — Data Landscape

See [`../data/README.md`](../data/README.md) for the full data dictionary, provenance and limitations. Summary: 1,338 policyholder records, 8 raw columns, no missing values, US-only, cross-sectional (no date field). **Observed data** — real, not synthetic.

## 06 — Architecture

See [`architecture.md`](architecture.md) for the full diagrams. Summary: `ingestion → data quality validation → cleaning/feature engineering → analytics → modeling`, each stage a separate tested module, orchestrated by `run_pipeline.py`. All stages listed are **Implemented**; a future-state production architecture is documented separately and clearly labeled **Proposed**.

## 07 — Methodology

See [`methodology.md`](methodology.md) for the full walkthrough (data quality dimensions, hypothesis, feature engineering, baseline, model comparison, evaluation, interpretation). Every technique used is tied to a specific question it answers — no technique appears merely for demonstration.

## 08 — Findings

- **Duplicate record risk (Data Quality).** One exact duplicate policyholder record was present in the raw data. Uncorrected, duplicate records inflate aggregate cost figures in any downstream reporting built on this table.
- **Mislabeled risk flag (Data Quality).** The field named `discount_eligibility` does not describe a discount program — it statistically behaves as a smoking-status indicator (mean expenses US$8,441 for `no` vs US$32,050 for `yes`). A dashboard or report built on the raw label would misrepresent what is actually driving the numbers to a business audience.
- **Unreliable derived field (Data Quality).** The `premium` field is nominally a function of `expenses`, but the ratio between them takes three different, undocumented values across the dataset (1%, 2%, 4%, non-conforming in 535 of 1,338 rows relative to the dominant rate). It cannot be trusted as a feature without the source system's actual pricing rule, so it was excluded from modeling entirely.
- **Compounding risk, not additive risk (Data Science).** Smoking alone and obesity alone each raise average expenses, but the two together raise it far more than their individual effects would predict: US$41,558/year for the obese-and-smoker group vs US$9,839/year for everyone else — a >4x gap that a model treating the two factors independently would understate.
- **Domain-informed features beat both a naive linear model and a nonlinear benchmark (Data Science).** The four-feature engineered linear model (R²=0.9022, MAE≈US$2,413) outperformed the raw-feature linear model (R²=0.8069, MAE≈US$4,177) and a 300-tree Random Forest given the same raw features (R²=0.8983, MAE≈US$2,466) on identical held-out data. All figures are **Observed Results** — regenerate with `python run_pipeline.py`; current values are also written to `reports/model_metrics.json` and `reports/data_quality_report.json`.

## 09 — Business Impact

**Estimated impact**, not quantified in dollars (no real premium/loss data was available for this engagement): more accurate identification and pricing of the highest-risk applicant segment reduces the degree to which lower-risk policyholders implicitly subsidize it, improving both loss-ratio accuracy and pricing fairness. The data quality findings above represent **risk exposure** in a different sense — if `discount_eligibility` or `premium` were consumed downstream under their original labels/values without this investigation, any dashboard or pricing rule built on top of them would be materially wrong.

## 10 — Solution

**Implemented:** a five-stage, tested Python pipeline (`run_pipeline.py`) covering schema-validated ingestion, a four-dimension data quality assessment, evidence-based cleaning and feature engineering, descriptive/diagnostic analytics with saved figures, and a four-way model comparison with saved metrics and model artifacts.

**Demonstrated:** the full pipeline was run end-to-end against the delivered dataset; all reported figures in this document are the actual output of that run, not illustrative placeholders.

**Production evolution:** see section 14 below.

## 11 — Dashboard / Visualization

Each figure in `reports/figures/` answers a specific business question:

| Figure | Question | Insight |
|---|---|---|
| `expenses_distribution.png` | How is annual cost distributed across the book? | Heavily right-skewed — most policyholders are low-cost, a minority drive very high cost. |
| `correlation_heatmap.png` | Which numeric factors move together with expense? | `obese_smoker_interaction` and `is_smoker` show the strongest association with `expenses`. |
| `expenses_by_smoker.png` | Does smoking status alone separate cost tiers? | Yes, but with wide within-group spread — smoking alone is not sufficient to explain the highest-cost outliers. |
| `age_vs_expenses_by_smoker.png` | Does the age-cost relationship differ by smoking status, and is it linear? | Smokers show a materially steeper, less linear age effect — motivating the `age_squared` feature. |

## 12 — Technology Stack

```text
Data Layer
CSV (file-based; see docs/architecture.md for a database-backed future state)

Analytics
Python, pandas, NumPy

Machine Learning
scikit-learn, statsmodels

Visualization
matplotlib, seaborn

Engineering
pytest, joblib, Git
```

## 13 — Limitations

- Source data is a single cross-sectional snapshot with no date field — no trend or seasonality analysis is possible.
- No claim-level or diagnosis-level detail; only policyholder-level aggregate annual expense.
- `premium` was excluded rather than repaired, because no documented business rule could be recovered from the data alone — a real engagement would require access to the source pricing system.
- No hyperparameter tuning or cross-validation was performed (see `docs/methodology.md` for the rationale).
- This is a demonstrative analytical exercise, not a deployed underwriting system — no real premium or claims outcome data was available to compute a dollar-denominated business impact.

## 14 — Production Evolution

```text
PROTOTYPE (this repository)
   |
VALIDATION (cross-validation, hold-out calibration by region/age band)
   |
MVP (scoring service behind an internal API, champion/challenger vs current pricing table)
   |
PRODUCTION PIPELINE (scheduled ingestion from the policy admin system, feature store)
   |
MONITORING (data drift, prediction drift, model performance decay tracked over time)
   |
GOVERNANCE (model documentation, fairness/bias review across protected attributes, actuarial sign-off)
   |
SCALABLE DATA PLATFORM
```

See `docs/architecture.md` for the corresponding future-state architecture diagram. None of this is implemented; it is the documented path from this case study to a production pricing input.

## 15 — Key Takeaways

1. Two individually modest risk factors (smoking, obesity) combine into a >4x cost gap that no additive model would predict — this is the central, testable claim of the case study, and it is enforced by an automated test (`tests/test_model.py::test_engineered_linear_model_outperforms_raw_linear_model`).
2. A small, hypothesis-driven feature set outperformed both a naive linear model and a heavier nonlinear model — sophistication was not the lever that improved accuracy; domain knowledge was.
3. Data quality issues (a mislabeled risk flag, an unreliable derived field, a duplicate record) were present in a dataset that looked clean at a glance (zero missing values, zero out-of-range values) — completeness and validity checks alone would have missed all three.
4. Henao Intelligence's demonstrated capability here is the full chain: profile the data, let profiling evidence drive cleaning and feature decisions, and validate the resulting model against both a baseline and an alternative approach before trusting the conclusion.
5. The path from this prototype to a production pricing input is documented and scoped (section 14) — this case study is explicit about what would still need to happen before real premium decisions could be based on it.
