"""Model development and evaluation for medical expense prediction.

Business question: given a policyholder's demographic and risk profile,
what medical expense level should be expected? A reliable estimate supports
underwriting and premium-setting decisions.

Three models are compared against a mean-prediction baseline:

- Baseline: predicts the training-set mean expense for every policyholder.
- Model A (Linear - Raw Features): linear regression on the cleaned,
  encoded features as delivered by the source system.
- Model B (Linear - Engineered Features): linear regression on a small set
  of engineered features (age^2, obesity flag, obesity-smoker interaction)
  that reflect the diagnostic finding that obesity compounds smoking risk.
- Model C (Random Forest): a nonlinear benchmark to check whether tree-based
  models capture the risk interaction without hand-engineered features.

Models are not selected for sophistication; they are selected to test
whether the domain-informed engineered features (Model B) meaningfully
outperform both the naive linear model (Model A) and a nonlinear
alternative (Model C). See docs/methodology.md for the full rationale.
"""
import json

import joblib
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import MODEL_METRICS_PATH, MODELS_DIR, RANDOM_STATE, TARGET_COLUMN

RAW_NUMERIC_FEATURES = ["age", "bmi", "children"]
RAW_CATEGORICAL_FEATURES = ["gender", "smoker", "region"]

ENGINEERED_FEATURES = ["age_squared", "children", "is_smoker", "obese_smoker_interaction"]


def _evaluate(y_true, y_pred) -> dict:
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 2),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }


def _split(df: pd.DataFrame):
    return train_test_split(df, test_size=0.2, random_state=RANDOM_STATE)


def train_baseline(train_df: pd.DataFrame, test_df: pd.DataFrame) -> dict:
    dummy = DummyRegressor(strategy="mean")
    dummy.fit(train_df[["age"]], train_df[TARGET_COLUMN])
    y_pred = dummy.predict(test_df[["age"]])
    return _evaluate(test_df[TARGET_COLUMN], y_pred)


def train_linear_raw(train_df: pd.DataFrame, test_df: pd.DataFrame):
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), RAW_NUMERIC_FEATURES),
            ("cat", OneHotEncoder(drop="first"), RAW_CATEGORICAL_FEATURES),
        ]
    )
    pipeline = Pipeline([("preprocess", preprocessor), ("model", LinearRegression())])
    features = RAW_NUMERIC_FEATURES + RAW_CATEGORICAL_FEATURES
    pipeline.fit(train_df[features], train_df[TARGET_COLUMN])
    y_pred = pipeline.predict(test_df[features])
    return pipeline, _evaluate(test_df[TARGET_COLUMN], y_pred)


def train_linear_engineered(train_df: pd.DataFrame, test_df: pd.DataFrame):
    scaler = StandardScaler()
    X_train = scaler.fit_transform(train_df[ENGINEERED_FEATURES])
    X_test = scaler.transform(test_df[ENGINEERED_FEATURES])

    model = LinearRegression()
    model.fit(X_train, train_df[TARGET_COLUMN])
    y_pred = model.predict(X_test)

    pipeline = Pipeline([("scale", scaler), ("model", model)])
    metrics = _evaluate(test_df[TARGET_COLUMN], y_pred)

    ols_model = sm.OLS(train_df[TARGET_COLUMN].values, sm.add_constant(X_train)).fit()
    ols_summary = ols_model.summary(xname=["const"] + ENGINEERED_FEATURES).as_text()

    return pipeline, metrics, ols_summary


def train_random_forest(train_df: pd.DataFrame, test_df: pd.DataFrame):
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", "passthrough", RAW_NUMERIC_FEATURES),
            ("cat", OneHotEncoder(drop="first"), RAW_CATEGORICAL_FEATURES),
        ]
    )
    pipeline = Pipeline(
        [
            ("preprocess", preprocessor),
            ("model", RandomForestRegressor(n_estimators=300, max_depth=6, random_state=RANDOM_STATE)),
        ]
    )
    features = RAW_NUMERIC_FEATURES + RAW_CATEGORICAL_FEATURES
    pipeline.fit(train_df[features], train_df[TARGET_COLUMN])
    y_pred = pipeline.predict(test_df[features])
    return pipeline, _evaluate(test_df[TARGET_COLUMN], y_pred)


def run_modeling(df: pd.DataFrame, save: bool = True) -> dict:
    train_df, test_df = _split(df)

    baseline_metrics = train_baseline(train_df, test_df)
    linear_raw_pipeline, linear_raw_metrics = train_linear_raw(train_df, test_df)
    linear_eng_pipeline, linear_eng_metrics, ols_summary = train_linear_engineered(train_df, test_df)
    rf_pipeline, rf_metrics = train_random_forest(train_df, test_df)

    results = {
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "random_state": RANDOM_STATE,
        "models": {
            "baseline_mean": baseline_metrics,
            "linear_raw_features": linear_raw_metrics,
            "linear_engineered_features": linear_eng_metrics,
            "random_forest": rf_metrics,
        },
    }

    if save:
        MODEL_METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(MODEL_METRICS_PATH, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(linear_raw_pipeline, MODELS_DIR / "linear_raw_features.joblib")
        joblib.dump(linear_eng_pipeline, MODELS_DIR / "linear_engineered_features.joblib")
        joblib.dump(rf_pipeline, MODELS_DIR / "random_forest.joblib")

        with open(MODELS_DIR / "ols_summary_engineered_features.txt", "w", encoding="utf-8") as f:
            f.write(ols_summary)

    return results
