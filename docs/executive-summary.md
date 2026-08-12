# Executive Summary

## Business Problem

A health insurer's expected medical cost per applicant is not well
explained by adding up individual risk factors one at a time. Pricing built
on that naive assumption risks under-pricing the highest-risk segment and
misallocating premium across the rest of the book.

## Analytical Objective

Determine which applicant attributes drive medical expenses, quantify how
strongly, and test whether a domain-informed risk model outperforms both a
naive linear model and a nonlinear machine-learning benchmark.

## Main Finding

**Observed result.** Smoking status and obesity do not add — they compound.
Policyholders who are both smokers and clinically obese (BMI >= 30) average
**US$41,558** in annual expenses, versus **US$9,839** for everyone else in
the dataset — more than 4x. Smoking alone (US$32,050 vs US$8,441) and
obesity alone (US$15,572 vs US$10,714) each move cost, but neither
individually explains the size of the combined-risk group's cost.

A linear regression built on four features that encode this interaction —
`age_squared`, `children`, `is_smoker`, `obese_smoker_interaction` —
explains **90.2%** of the variance in expenses on held-out data (R²=0.9022),
outperforming both a linear model fed the raw fields directly (R²=0.8069)
and a 300-tree Random Forest given the same raw fields (R²=0.8983). A small,
interpretable, hypothesis-driven feature set beat a more complex model
trained without that domain knowledge.

## Business Impact

**Estimated impact.** A pricing process that recognizes the smoker-obesity
interaction can price the highest-risk ~10% of the book more accurately
instead of implicitly subsidizing it with premium collected from
lower-risk segments — improving both loss-ratio accuracy and pricing
fairness across the portfolio. This is a directional, not quantified,
business impact: no real premium or loss data was available to compute a
dollar figure.

## Solution

A reproducible, tested, five-stage pipeline (ingestion → data quality
validation → cleaning/feature engineering → analytics → modeling) that
turns the raw applicant table into (1) a documented Data Quality Score and
findings, (2) evidence-based visual analytics, and (3) a compared set of
expense-prediction models with a clear winner and a documented rationale
for why it wins.

## For the Technical Reader

Continue to [`docs/business-context.md`](business-context.md),
[`docs/methodology.md`](methodology.md) and
[`docs/architecture.md`](architecture.md) for the full data quality
assessment, modeling methodology, and system architecture.
