# Methodology

This project follows two connected analytical tracks: a **Data Quality**
assessment of the source table, and a **Data Science** track that predicts
annual medical expenses from policyholder attributes. The Data Quality
findings directly shape the Data Science feature set — this is not two
disconnected exercises.

## Part 1 — Data Quality Assessment

**Why:** Any predictive model is only as trustworthy as the fields feeding
it. Before engineering features or training anything, the raw table (`data/raw/insurance.csv`)
was profiled against the four dimensions implemented in
`src/validation/data_quality.py`: completeness, uniqueness, validity and
consistency.

| Dimension | Method | Result |
|---|---|---|
| Completeness | Null-count per column | No missing values in any of the 8 columns (score 1.0) |
| Uniqueness | Full-row duplicate detection | 1 exact duplicate record found (row removed during cleaning) |
| Validity | Domain-range checks (age 0-120, bmi 0-80, children 0-10, expenses >= 0, categorical value sets) | No out-of-range or invalid categorical values |
| Consistency | `premium / expenses` ratio, expected to be a single documented rate | Ratio takes 3 distinct values (1%, 2%, 4%) across 1,338 rows, with no documented rule found in the source system |

**Data Quality Score:** computed as the unweighted average of the four
dimension scores and written to `reports/data_quality_report.json` on every
pipeline run (Observed Result — regenerate with `python run_pipeline.py`).

**Two additional findings shaped the modeling approach directly:**

1. **Misleading column name.** `discount_eligibility` (`yes`/`no`) does not
   behave like a discount flag. Grouping `expenses` by this column produces
   a ~US$8.4K mean for `no` and a ~US$32K mean for `yes` — the exact pattern
   associated with smoking status in this domain, not a discount program.
   Left unrenamed, this column would likely be misread by a business
   stakeholder skimming a dashboard. It is renamed to `smoker` during
   cleaning (`src/preprocessing/clean_transform.py::clean_data`), and that
   rename is asserted by `tests/test_preprocessing.py`.

2. **Target leakage risk in `premium`.** Because `premium` is arithmetically
   derived from `expenses` (just at an inconsistent, undocumented rate), including
   it as a model feature would let the model partially "see" the answer
   through a back door. It is dropped before any feature engineering or
   training.

## Part 2 — Data Science: Expense Prediction

### Business Problem

Given an applicant's demographic and risk profile, estimate their expected
annual medical expense to support premium-setting.

### Hypothesis

Age, BMI, smoking status and dependents each contribute to cost, but
smoking status and obesity are hypothesized to interact multiplicatively
rather than additively — the cost of being both a smoker and obese is
expected to exceed the sum of the two individual effects.

### Data Collection

`data/raw/insurance.csv` — 1,338 policyholder records, 8 columns, no
temporal dimension (cross-sectional). See `data/README.md` for the full
schema and provenance, including the fact that the delivered file was a ZIP
archive mislabeled with a `.csv` extension.

### Data Profiling

Summarized above (Part 1) and reproducible via
`src.validation.data_quality.generate_data_quality_report`.

### Feature Engineering

Implemented in `src/preprocessing/clean_transform.py::engineer_features`:

- `age_squared` — captures the non-linear (accelerating) relationship
  between age and expected cost visible in the exploratory scatterplot
  (`reports/figures/age_vs_expenses_by_smoker.png`).
- `is_obese` — binary flag, BMI >= 30 (standard clinical obesity threshold).
- `is_smoker` — binary encoding of the corrected `smoker` field.
- `obese_smoker_interaction` — product of `is_obese` and `is_smoker`,
  directly encoding the compounded-risk hypothesis above.

### Baseline

A `DummyRegressor` predicting the training-set mean expense for every
policyholder (`src/models/train.py::train_baseline`). Any model that cannot
beat this baseline provides no decision value over "assume everyone costs
the average."

### Model Development

Three models were trained and compared against the baseline on an identical
80/20 train/test split (`random_state=42`, fixed for reproducibility):

| Model | Features | Why this model |
|---|---|---|
| Linear — Raw Features | `age`, `bmi`, `children`, `gender`, `smoker`, `region` (scaled/one-hot encoded) | Reproduces the naive approach of feeding the corrected raw fields directly into linear regression, as a fair comparison point. |
| Linear — Engineered Features | `age_squared`, `children`, `is_smoker`, `obese_smoker_interaction` | Tests the compounded-risk hypothesis directly; a small, interpretable feature set. |
| Random Forest | Same raw features as the linear-raw model | Nonlinear benchmark — checks whether a tree ensemble captures the same interaction without it being hand-engineered, and whether the engineered-feature linear model's edge is real or an artifact of feature choice. |

All preprocessing (scaling, one-hot encoding) is fit only on the training
split, inside `sklearn` `Pipeline`/`ColumnTransformer` objects, to avoid
leaking test-set statistics into training.

### Model Evaluation

Metrics: MAE, RMSE and R² on the held-out test set, written to
`reports/model_metrics.json` on every run (Observed Result). See
`docs/case-study.md` for the current numbers and their interpretation.
`tests/test_model.py` asserts, as a regression-safety net, that every
trained model beats the baseline and that the engineered-feature linear
model beats the raw-feature linear model — the central empirical claim of
this case study.

### Interpretation

For the engineered-feature linear model, an OLS fit
(`statsmodels`) is produced alongside the `sklearn` model purely for
coefficient interpretability and written to
`models/ols_summary_engineered_features.txt`. This lets a technical reader
see coefficient signs, magnitudes and significance rather than trusting a
black-box prediction.

### Business Application

The model output is an expected annual expense per applicant. It is
intended to **support** underwriting/pricing judgment, not replace it: see
`docs/case-study.md` (Business Impact) and `docs/case-study.md` (Limitations)
for how this would need to evolve before touching real pricing decisions.

## Limitations of This Methodology

- No hyperparameter search was performed for the Random Forest; the depth/estimator count are reasonable defaults, not tuned optima. Given a linear model already matches or exceeds it, tuning was not pursued (avoiding complexity that would not change the business conclusion).
- No k-fold cross-validation — a single train/test split is used for clarity and speed; a production system should cross-validate to get a confidence interval on the reported metrics rather than a point estimate.
- `regressors`, the summary package used in the original prototype script (`legacy/gastos-medicos_original_colab_script.py`), was replaced with `statsmodels`, a maintained, standard library, for reproducibility outside of Google Colab.
