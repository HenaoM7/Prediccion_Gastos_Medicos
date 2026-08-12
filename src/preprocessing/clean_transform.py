"""Cleaning and feature engineering for the insurance dataset.

Cleaning decisions are informed by the findings in
`src/validation/data_quality.py` and documented in `docs/methodology.md`:

- Exact duplicate policyholder rows are removed.
- `discount_eligibility` is renamed to `smoker`: profiling shows it splits
  the population into the same low/high-cost groups associated with
  smoking status in the source domain, not a discount program.
- `premium` is dropped. It is derived from `expenses` under an undocumented
  and inconsistent rule (see consistency check), so keeping it would leak
  the target into the feature set under a different name.

Feature engineering reproduces and formalizes the risk interaction observed
during exploratory analysis: obesity (BMI >= 30) compounds the cost impact
of smoking far more than either factor alone.
"""
import pandas as pd

from src.config import CLEAN_CSV_PATH

OBESITY_BMI_THRESHOLD = 30.0


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(keep="first").reset_index(drop=True)
    df = df.rename(columns={"discount_eligibility": "smoker"})
    df = df.drop(columns=["premium"])
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["age_squared"] = df["age"] ** 2
    df["is_obese"] = (df["bmi"] >= OBESITY_BMI_THRESHOLD).astype(int)
    df["is_smoker"] = (df["smoker"] == "yes").astype(int)
    df["obese_smoker_interaction"] = df["is_obese"] * df["is_smoker"]
    return df


def run_preprocessing(df: pd.DataFrame, save: bool = True) -> pd.DataFrame:
    cleaned = clean_data(df)
    engineered = engineer_features(cleaned)

    if save:
        CLEAN_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
        engineered.to_csv(CLEAN_CSV_PATH, index=False)

    return engineered
