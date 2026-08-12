import pandas as pd
import pytest

from src.ingestion.load_data import SchemaError, load_raw_data
from src.validation.data_quality import (
    assess_completeness,
    assess_consistency,
    assess_uniqueness,
    assess_validity,
    generate_data_quality_report,
)


@pytest.fixture(scope="module")
def raw_df():
    return load_raw_data()


def test_raw_data_loads_expected_shape(raw_df):
    assert len(raw_df) == 1338
    assert raw_df.shape[1] == 8


def test_schema_validation_rejects_missing_columns(tmp_path):
    bad_csv = tmp_path / "bad_insurance.csv"
    pd.DataFrame({"age": [30], "bmi": [25.0]}).to_csv(bad_csv, index=False)

    with pytest.raises(SchemaError):
        load_raw_data(path=bad_csv)


def test_schema_validation_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_raw_data(path=tmp_path / "does_not_exist.csv")


def test_completeness_reports_no_missing_values(raw_df):
    result = assess_completeness(raw_df)
    assert result["missing_cells"] == 0
    assert result["completeness_score"] == 1.0


def test_uniqueness_detects_known_duplicate(raw_df):
    result = assess_uniqueness(raw_df)
    assert result["duplicate_rows"] == 1


def test_validity_flags_no_out_of_range_values(raw_df):
    result = assess_validity(raw_df)
    assert result["violations"] == {}
    assert result["validity_score"] == 1.0


def test_consistency_detects_premium_ratio_anomaly(raw_df):
    result = assess_consistency(raw_df)
    assert len(result["premium_expense_ratio_distribution"]) > 1
    assert result["non_conforming_rows"] > 0


def test_overall_data_quality_score_in_valid_range(raw_df):
    report = generate_data_quality_report(raw_df, save=False)
    assert 0.0 <= report["data_quality_score"] <= 1.0
    assert len(report["business_findings"]) == 3
