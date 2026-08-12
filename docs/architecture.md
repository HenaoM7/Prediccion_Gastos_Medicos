# Architecture

## Maturity Classification

**Level 2 — Business Prototype**, moving toward **Level 4 — Professional
Case Study**: the pipeline is fully implemented, tested and reproducible
end-to-end on the delivered dataset, with documented business context and
methodology. It has not been deployed, monitored, or exposed as a service —
see Production Evolution below for what Level 5 would require.

## Implemented Architecture

Everything below is real, runnable code in this repository — none of it is
aspirational.

```text
SOURCE FILE
  data/raw/insurance_source.zip (delivered as "insurance.csv", actually a ZIP)
  data/raw/insurance.csv (extracted table, 1,338 rows x 8 columns)
        |
        v
INGESTION            src/ingestion/load_data.py
  - loads the raw CSV
  - validates column presence and dtypes against a declared schema
  - fails fast (SchemaError / FileNotFoundError) on drift
        |
        v
DATA QUALITY VALIDATION   src/validation/data_quality.py
  - completeness, uniqueness, validity, consistency checks
  - Data Quality Score + business-facing findings
  - reports/data_quality_report.json
        |
        v
TRANSFORMATION (cleaning + feature engineering)   src/preprocessing/clean_transform.py
  - drop duplicate rows
  - rename discount_eligibility -> smoker (evidence-based correction)
  - drop premium (target-leakage risk, unreliable rule)
  - engineer age_squared, is_obese, is_smoker, obese_smoker_interaction
  - data/processed/insurance_clean.csv
        |
        v
ANALYTICS (descriptive + diagnostic)   src/analytics/eda.py
  - summary statistics, group means, correlation matrix
  - reports/eda_summary.json
  - reports/figures/*.png
        |
        v
MODELING   src/models/train.py
  - baseline (mean), linear (raw), linear (engineered), random forest
  - fixed train/test split, sklearn Pipelines (no leakage)
  - reports/model_metrics.json
  - models/*.joblib, models/ols_summary_engineered_features.txt
        |
        v
ORCHESTRATION   run_pipeline.py
  - runs all of the above in order, prints a step-by-step summary
```

## Data Flow Diagram

```text
BUSINESS SOURCE
  Insurer applicant records (demographics + risk factors + cost)
        |
        v
DATA INGESTION
  Schema-validated CSV load
        |
        v
DATA VALIDATION
  4-dimension Data Quality Score + business findings
        |
        v
DATA TRANSFORMATION
  Cleaning, corrected labels, leakage-safe feature engineering
        |
        v
ANALYTICAL DATASET
  data/processed/insurance_clean.csv
        |
        v
ANALYTICS / ML
  Descriptive & diagnostic analytics + 4 compared regression models
        |
        v
BUSINESS INSIGHTS
  Which risk factors drive cost, and by how much (docs/case-study.md)
        |
        v
DECISION SUPPORT
  Expected-cost estimates to inform underwriting/pricing judgment
```

## Software Structure

```text
Prediccion_Gastos_Medicos/
├── run_pipeline.py            # single entrypoint, orchestrates the 5 stages
├── src/
│   ├── config.py               # paths, target column, constants — single source of truth
│   ├── ingestion/load_data.py
│   ├── validation/data_quality.py
│   ├── preprocessing/clean_transform.py
│   ├── analytics/eda.py
│   └── models/train.py
├── tests/                      # pytest — data quality, preprocessing, model tests
├── data/
│   ├── raw/                    # source files, unmodified
│   └── processed/               # pipeline output (generated, not committed)
├── reports/                    # generated JSON reports + figures
├── models/                     # generated model artifacts (not committed)
├── docs/                       # this case study's documentation set
└── legacy/                     # original Colab prototype script, kept for traceability
```

Each pipeline stage is a separate, independently testable module with a
single responsibility — this is the minimum structure needed to keep
ingestion, validation, transformation, analytics and modeling from becoming
one monolithic script, without introducing infrastructure the project does
not need.

## Future-State Architecture (Proposed, Not Implemented)

```text
SOURCE SYSTEMS (policy admin / underwriting system)
        |
        v
SCHEDULED INGESTION (e.g. daily batch extract)
        |
        v
DATA VALIDATION GATE (fails the run if Data Quality Score drops below threshold)
        |
        v
FEATURE STORE (versioned, so training and scoring use identical feature logic)
        |
        v
MODEL TRAINING (scheduled retraining + experiment tracking)
        |
        v
MODEL REGISTRY (versioned, with a champion/challenger process)
        |
        v
SCORING SERVICE (real-time or batch API for underwriting to call)
        |
        v
MONITORING (data drift, prediction drift, model performance decay)
        |
        v
UNDERWRITING DECISION SUPPORT
```

This future state is **not implemented** in this repository. It is the
natural next step described in `docs/case-study.md` (Production Evolution)
for an organization that wanted to move this from a case study into a
production pricing input.
