import numpy as np
import pytest

from src.ingestion.load_data import load_raw_data
from src.models.train import ENGINEERED_FEATURES, TARGET_COLUMN, run_modeling
from src.preprocessing.clean_transform import run_preprocessing


@pytest.fixture(scope="module")
def clean_df():
    raw_df = load_raw_data()
    return run_preprocessing(raw_df, save=False)


@pytest.fixture(scope="module")
def model_results(clean_df):
    return run_modeling(clean_df, save=False)


def test_all_models_report_required_metrics(model_results):
    for name, metrics in model_results["models"].items():
        assert {"mae", "rmse", "r2"}.issubset(metrics), f"{name} missing metric keys"
        assert not np.isnan(metrics["mae"])
        assert not np.isnan(metrics["rmse"])
        assert not np.isnan(metrics["r2"])


def test_engineered_features_columns_exclude_target(clean_df):
    assert TARGET_COLUMN not in ENGINEERED_FEATURES
    assert set(ENGINEERED_FEATURES).issubset(clean_df.columns)


def test_trained_models_beat_mean_baseline(model_results):
    baseline_r2 = model_results["models"]["baseline_mean"]["r2"]
    for name in ("linear_raw_features", "linear_engineered_features", "random_forest"):
        assert model_results["models"][name]["r2"] > baseline_r2, f"{name} did not beat the baseline"


def test_engineered_linear_model_outperforms_raw_linear_model(model_results):
    """Regression sanity check for the case study's central claim: the
    domain-informed obesity-smoker interaction improves fit over the naive
    linear model. If this stops holding, the methodology narrative in
    docs/case-study.md needs to be revisited.
    """
    raw_r2 = model_results["models"]["linear_raw_features"]["r2"]
    engineered_r2 = model_results["models"]["linear_engineered_features"]["r2"]
    assert engineered_r2 > raw_r2


def test_train_test_split_sizes_are_consistent(model_results, clean_df):
    assert model_results["train_rows"] + model_results["test_rows"] == len(clean_df)
