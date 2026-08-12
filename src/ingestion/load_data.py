"""Data ingestion: load the raw insurance dataset and validate its schema."""
import pandas as pd

from src.config import RAW_CSV_PATH, RAW_SCHEMA


class SchemaError(ValueError):
    """Raised when the raw file does not match the expected schema."""


def load_raw_data(path=RAW_CSV_PATH) -> pd.DataFrame:
    """Load the raw CSV and validate columns/dtypes against RAW_SCHEMA.

    Fails fast on schema drift so downstream steps never silently run
    against a source file that no longer matches assumptions.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"Raw data file not found at {path}. "
            "Place the source insurance dataset at this path before running the pipeline."
        )

    df = pd.read_csv(path)

    missing_cols = set(RAW_SCHEMA) - set(df.columns)
    if missing_cols:
        raise SchemaError(f"Raw data is missing expected columns: {sorted(missing_cols)}")

    dtype_mismatches = {
        col: (str(df[col].dtype), expected_dtype)
        for col, expected_dtype in RAW_SCHEMA.items()
        if str(df[col].dtype) != expected_dtype
    }
    if dtype_mismatches:
        raise SchemaError(f"Raw data has unexpected dtypes: {dtype_mismatches}")

    return df
