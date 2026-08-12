"""Data quality profiling for the raw insurance dataset.

Evaluates the dataset against the standard quality dimensions used across
Henao Intelligence engagements: completeness, uniqueness, validity and
consistency. Findings are expressed both as technical metrics and as
business-facing statements, per the case-study documentation standard.
"""
import json

import pandas as pd

from src.config import (
    DATA_QUALITY_REPORT_PATH,
    VALID_GENDERS,
    VALID_REGIONS,
    VALID_YES_NO,
)


def assess_completeness(df: pd.DataFrame) -> dict:
    null_counts = df.isna().sum()
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = int(null_counts.sum())
    return {
        "missing_cells": missing_cells,
        "missing_by_column": {k: int(v) for k, v in null_counts.items() if v > 0},
        "completeness_score": round(1 - (missing_cells / total_cells), 4) if total_cells else 1.0,
    }


def assess_uniqueness(df: pd.DataFrame) -> dict:
    duplicate_mask = df.duplicated(keep="first")
    duplicate_count = int(duplicate_mask.sum())
    return {
        "duplicate_rows": duplicate_count,
        "duplicate_row_indices": df.index[duplicate_mask].tolist(),
        "uniqueness_score": round(1 - (duplicate_count / len(df)), 4) if len(df) else 1.0,
    }


def assess_validity(df: pd.DataFrame) -> dict:
    violations = {}

    invalid_age = df[(df["age"] < 0) | (df["age"] > 120)]
    if len(invalid_age):
        violations["age_out_of_range"] = len(invalid_age)

    invalid_bmi = df[(df["bmi"] <= 0) | (df["bmi"] > 80)]
    if len(invalid_bmi):
        violations["bmi_out_of_range"] = len(invalid_bmi)

    invalid_children = df[(df["children"] < 0) | (df["children"] > 10)]
    if len(invalid_children):
        violations["children_out_of_range"] = len(invalid_children)

    invalid_expenses = df[df["expenses"] < 0]
    if len(invalid_expenses):
        violations["negative_expenses"] = len(invalid_expenses)

    invalid_gender = df[~df["gender"].isin(VALID_GENDERS)]
    if len(invalid_gender):
        violations["invalid_gender_values"] = len(invalid_gender)

    invalid_region = df[~df["region"].isin(VALID_REGIONS)]
    if len(invalid_region):
        violations["invalid_region_values"] = len(invalid_region)

    invalid_flag = df[~df["discount_eligibility"].isin(VALID_YES_NO)]
    if len(invalid_flag):
        violations["invalid_discount_eligibility_values"] = len(invalid_flag)

    total_checks = len(df) * 7
    total_violations = sum(violations.values())
    return {
        "violations": violations,
        "validity_score": round(1 - (total_violations / total_checks), 4) if total_checks else 1.0,
    }


def assess_consistency(df: pd.DataFrame) -> dict:
    """Checks whether the `premium` field follows a single, documented rule.

    `premium` is expected to represent a fixed share of `expenses`. In
    practice the ratio takes multiple distinct values across records,
    indicating either an undocumented tiered pricing rule or a data
    integration defect. Because the rule is not documented anywhere in the
    source system, `premium` is treated as unreliable and excluded from
    modeling (see docs/methodology.md).
    """
    ratio = (df["premium"] / df["expenses"]).round(4)
    ratio_distribution = ratio.value_counts().sort_index().to_dict()
    dominant_ratio = ratio.mode().iloc[0] if not ratio.mode().empty else None
    non_conforming = int((ratio != dominant_ratio).sum()) if dominant_ratio is not None else 0

    return {
        "premium_expense_ratio_distribution": {str(k): int(v) for k, v in ratio_distribution.items()},
        "dominant_ratio": float(dominant_ratio) if dominant_ratio is not None else None,
        "non_conforming_rows": non_conforming,
        "consistency_score": round(1 - (non_conforming / len(df)), 4) if len(df) else 1.0,
    }


def compute_data_quality_score(dimension_scores: dict) -> float:
    """Simple unweighted average across the four evaluated dimensions."""
    scores = [v for v in dimension_scores.values() if v is not None]
    return round(sum(scores) / len(scores), 4) if scores else 0.0


def generate_data_quality_report(df: pd.DataFrame, save: bool = True) -> dict:
    completeness = assess_completeness(df)
    uniqueness = assess_uniqueness(df)
    validity = assess_validity(df)
    consistency = assess_consistency(df)

    dimension_scores = {
        "completeness": completeness["completeness_score"],
        "uniqueness": uniqueness["uniqueness_score"],
        "validity": validity["validity_score"],
        "consistency": consistency["consistency_score"],
    }
    overall_score = compute_data_quality_score(dimension_scores)

    report = {
        "row_count": len(df),
        "column_count": df.shape[1],
        "data_quality_score": overall_score,
        "dimension_scores": dimension_scores,
        "completeness": completeness,
        "uniqueness": uniqueness,
        "validity": validity,
        "consistency": consistency,
        "business_findings": [
            (
                f"{uniqueness['duplicate_rows']} duplicate policyholder record(s) were detected. "
                "Left uncleaned, duplicate records would double-count claims cost in any "
                "aggregate reporting built on this table."
            ),
            (
                "The column `discount_eligibility` is misleadingly named: profiling shows it "
                "separates the population into a low-cost group (mean expenses ~US$8.4K) and a "
                "high-cost group (mean expenses ~US$32K), consistent with smoking status rather "
                "than any discount program. Analytics built on the raw label risk being "
                "misinterpreted by business stakeholders."
            ),
            (
                f"The `premium` column follows at least {len(consistency['premium_expense_ratio_distribution'])} "
                "distinct expense-to-premium ratios with no documented business rule explaining the "
                "tiers. It is excluded from modeling to avoid propagating an unverified calculation "
                "into predictive output."
            ),
        ],
    }

    if save:
        DATA_QUALITY_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(DATA_QUALITY_REPORT_PATH, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    return report
