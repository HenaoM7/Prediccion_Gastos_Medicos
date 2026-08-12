"""End-to-end pipeline entrypoint: ingestion -> validation -> preprocessing
-> analytics -> modeling.

Usage:
    python run_pipeline.py
"""
from src.analytics.eda import run_eda
from src.ingestion.load_data import load_raw_data
from src.models.train import run_modeling
from src.preprocessing.clean_transform import run_preprocessing
from src.validation.data_quality import generate_data_quality_report


def main():
    print("[1/5] Ingesting raw data...")
    raw_df = load_raw_data()
    print(f"    Loaded {len(raw_df)} rows, {raw_df.shape[1]} columns.")

    print("[2/5] Running data quality assessment...")
    dq_report = generate_data_quality_report(raw_df)
    print(f"    Data Quality Score: {dq_report['data_quality_score']}")
    for finding in dq_report["business_findings"]:
        print(f"    - {finding}")

    print("[3/5] Cleaning and engineering features...")
    clean_df = run_preprocessing(raw_df)
    print(f"    Output: {len(clean_df)} rows, {clean_df.shape[1]} columns.")

    print("[4/5] Running exploratory / diagnostic analytics...")
    eda_report = run_eda(clean_df)
    print(f"    Generated {len(eda_report['figures_generated'])} figures.")

    print("[5/5] Training and evaluating models...")
    model_results = run_modeling(clean_df)
    for name, metrics in model_results["models"].items():
        print(f"    {name}: R2={metrics['r2']} MAE={metrics['mae']} RMSE={metrics['rmse']}")

    print("\nPipeline completed successfully. Reports written to /reports, models to /models.")


if __name__ == "__main__":
    main()
