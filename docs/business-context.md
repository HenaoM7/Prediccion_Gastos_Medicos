# Business Context

## Industry

Health insurance underwriting — the process by which an insurer estimates
the expected medical cost of a policyholder before setting a premium.

## Business Process

A health insurer collects a small set of self-reported and measured
attributes for each applicant (age, sex, BMI, number of dependents, smoking
status, region) and must translate them into an expected annual medical
expense. That expectation drives the premium offered, the risk pool the
policyholder is placed in, and reserve planning at the portfolio level.

## Organizational Context

This case study represents the actuarial/underwriting analytics function
inside a health insurer, or the analytics function of a broker/TPA that
supports pricing decisions on an insurer's behalf. It sits upstream of
premium-setting, not downstream — the model informs pricing, it is not a
claims-payment or fraud system.

## Stakeholders

- **Underwriting** — needs a defensible, explainable expected-cost estimate per applicant.
- **Actuarial / Pricing** — needs to know which risk factors move cost, and by how much, to calibrate rating tables.
- **Data Governance** — needs assurance that the data feeding pricing decisions is complete, unique, valid and internally consistent.

## Why the Problem Exists

Raw applicant attributes do not have a linear or additive relationship with
cost. In particular, a widely documented pattern in health-cost data is that
individual risk factors (e.g. smoking, obesity) interact rather than simply
add up — a smoker who is also obese costs disproportionately more than the
sum of "being a smoker" and "being obese" would suggest. An underwriting
process built on naive linear assumptions over raw fields under-prices this
compounded-risk segment and over-prices some lower-risk segments, misallocating
premium relative to true expected cost.

Additionally, the source data used for this case study exhibits several
integrity issues (see `docs/methodology.md` and `data/README.md`) that are
representative of a common precursor problem: pricing models are frequently
built on fields whose names and definitions have drifted from what they
actually measure, without anyone re-validating the assumption.
