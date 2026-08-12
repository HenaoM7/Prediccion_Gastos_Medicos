"""Descriptive and diagnostic analytics on the cleaned insurance dataset.

Produces the evidence base for the business findings documented in
docs/case-study.md: which risk factors are associated with medical expenses,
and how strongly.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import EDA_SUMMARY_PATH, FIGURES_DIR, TARGET_COLUMN

sns.set_theme(style="whitegrid", context="notebook")


def descriptive_summary(df: pd.DataFrame) -> dict:
    numeric_cols = ["age", "bmi", "children", TARGET_COLUMN]
    return {
        "numeric_summary": df[numeric_cols].describe().round(2).to_dict(),
        "expenses_by_smoker": df.groupby("smoker")[TARGET_COLUMN].mean().round(2).to_dict(),
        "expenses_by_region": df.groupby("region")[TARGET_COLUMN].mean().round(2).to_dict(),
        "expenses_by_obesity": df.groupby("is_obese")[TARGET_COLUMN].mean().round(2).to_dict(),
        "expenses_by_obese_smoker_interaction": df.groupby("obese_smoker_interaction")[TARGET_COLUMN]
        .mean()
        .round(2)
        .to_dict(),
    }


def diagnostic_correlations(df: pd.DataFrame) -> dict:
    numeric_cols = ["age", "bmi", "children", "is_smoker", "is_obese", "obese_smoker_interaction", TARGET_COLUMN]
    corr = df[numeric_cols].corr().round(4)
    return {"correlation_matrix": corr.to_dict()}


def generate_figures(df: pd.DataFrame) -> list:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    generated = []

    fig, ax = plt.subplots(figsize=(8, 5))
    df[TARGET_COLUMN].hist(bins=40, ax=ax)
    ax.set_title("Distribution of Medical Expenses")
    ax.set_xlabel("Expenses (USD)")
    ax.set_ylabel("Policyholders")
    path = FIGURES_DIR / "expenses_distribution.png"
    fig.savefig(path, bbox_inches="tight", dpi=120)
    plt.close(fig)
    generated.append(str(path))

    numeric_cols = ["age", "bmi", "children", "is_smoker", "is_obese", "obese_smoker_interaction", TARGET_COLUMN]
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(df[numeric_cols].corr(), annot=True, fmt=".2f", cmap="vlag", ax=ax)
    ax.set_title("Correlation Matrix - Risk Factors vs Expenses")
    path = FIGURES_DIR / "correlation_heatmap.png"
    fig.savefig(path, bbox_inches="tight", dpi=120)
    plt.close(fig)
    generated.append(str(path))

    fig, ax = plt.subplots(figsize=(7, 5))
    sns.boxplot(data=df, x="smoker", y=TARGET_COLUMN, ax=ax)
    ax.set_title("Expenses by Smoking Status")
    path = FIGURES_DIR / "expenses_by_smoker.png"
    fig.savefig(path, bbox_inches="tight", dpi=120)
    plt.close(fig)
    generated.append(str(path))

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=df, x="age", y=TARGET_COLUMN, hue="smoker", alpha=0.6, ax=ax)
    ax.set_title("Age vs Expenses by Smoking Status")
    path = FIGURES_DIR / "age_vs_expenses_by_smoker.png"
    fig.savefig(path, bbox_inches="tight", dpi=120)
    plt.close(fig)
    generated.append(str(path))

    return generated


def run_eda(df: pd.DataFrame, save: bool = True) -> dict:
    summary = descriptive_summary(df)
    correlations = diagnostic_correlations(df)
    figures = generate_figures(df) if save else []

    report = {**summary, **correlations, "figures_generated": figures}

    if save:
        EDA_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(EDA_SUMMARY_PATH, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

    return report
