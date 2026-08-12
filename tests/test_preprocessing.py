import pytest

from src.ingestion.load_data import load_raw_data
from src.preprocessing.clean_transform import clean_data, engineer_features


@pytest.fixture(scope="module")
def raw_df():
    return load_raw_data()


@pytest.fixture(scope="module")
def clean_df(raw_df):
    return clean_data(raw_df)


def test_clean_data_removes_duplicates(raw_df, clean_df):
    assert len(clean_df) == len(raw_df) - 1
    assert clean_df.duplicated().sum() == 0


def test_clean_data_renames_discount_eligibility_to_smoker(clean_df):
    assert "smoker" in clean_df.columns
    assert "discount_eligibility" not in clean_df.columns
    assert set(clean_df["smoker"].unique()) == {"yes", "no"}


def test_clean_data_drops_leakage_prone_premium_column(clean_df):
    assert "premium" not in clean_df.columns


def test_engineered_features_are_present_and_bounded(clean_df):
    engineered = engineer_features(clean_df)

    assert {"age_squared", "is_obese", "is_smoker", "obese_smoker_interaction"}.issubset(engineered.columns)
    assert (engineered["age_squared"] == engineered["age"] ** 2).all()
    assert engineered["is_obese"].isin([0, 1]).all()
    assert engineered["is_smoker"].isin([0, 1]).all()
    assert engineered["obese_smoker_interaction"].isin([0, 1]).all()

    # interaction must be the logical AND of its two components
    expected_interaction = engineered["is_obese"] * engineered["is_smoker"]
    assert (engineered["obese_smoker_interaction"] == expected_interaction).all()


def test_engineered_features_no_missing_values(clean_df):
    engineered = engineer_features(clean_df)
    assert engineered.isna().sum().sum() == 0
