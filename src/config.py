"""Central path and constant configuration for the pipeline."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_RAW_DIR = ROOT_DIR / "data" / "raw"
DATA_PROCESSED_DIR = ROOT_DIR / "data" / "processed"
REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
MODELS_DIR = ROOT_DIR / "models"

RAW_CSV_PATH = DATA_RAW_DIR / "insurance.csv"
CLEAN_CSV_PATH = DATA_PROCESSED_DIR / "insurance_clean.csv"
DATA_QUALITY_REPORT_PATH = REPORTS_DIR / "data_quality_report.json"
EDA_SUMMARY_PATH = REPORTS_DIR / "eda_summary.json"
MODEL_METRICS_PATH = REPORTS_DIR / "model_metrics.json"

TARGET_COLUMN = "expenses"
RANDOM_STATE = 42

# Raw schema as delivered by the source file (pre-cleaning column names).
RAW_SCHEMA = {
    "age": "int64",
    "gender": "object",
    "bmi": "float64",
    "children": "int64",
    "discount_eligibility": "object",
    "region": "object",
    "expenses": "float64",
    "premium": "float64",
}

VALID_REGIONS = {"southwest", "southeast", "northwest", "northeast"}
VALID_GENDERS = {"male", "female"}
VALID_YES_NO = {"yes", "no"}
