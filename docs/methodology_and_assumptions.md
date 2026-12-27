# CreditPulse Risk & Collections: Methodology and Assumptions

**Reviewed:** 2026-12-27  
**Purpose:** Document what the current pipeline computes, the assumptions it
uses, and the limitations that matter when interpreting its outputs.

## Scope

This project builds borrower-level risk features from application records and
monthly credit-history records, estimates probability of default (PD), and
compares four illustrative collections actions. It is an educational portfolio
analysis, not a production underwriting or collections decision system.

The pipeline entry point runs these stages in order:

1. `src/01_ingest_and_build_warehouse.py` loads the two CSV inputs and creates
   DuckDB/Parquet warehouse tables.
2. `src/02_run_sql_analytics.py` exports income-risk and borrower-level model
   inputs.
3. `src/03_train_pd_scorecard.py` trains and scores borrowers.
4. `src/04_collections_roi_simulator.py` selects and summarizes collections
   actions.
5. `src/05_generate_charts.py` creates the two charts under `assets/charts/`.

## Target and portfolio construction

The configured delinquency definition treats status codes `2`, `3`, `4`, and
`5` as bad (60+ days past due). Codes `3`, `4`, and `5` are the configured
severe-default group. The monthly fact table applies these flags to each
observation. The borrower-level model target is `1` when that borrower has any
60+ DPD observation in the available history; otherwise it is `0`.

Estimated exposure at default (EAD) is derived from monthly income:

```text
estimated_ead_inr = clamp((annual_income / 12) * 2.5, 25,000, 350,000)
```

Age and employment tenure are derived from day counts using 365.25 days per
year and rounded to one decimal place. Positive `DAYS_EMPLOYED` values are
mapped to zero years; non-positive values use their absolute value.

The credit-history cohort table records the minimum and maximum
`MONTHS_BALANCE` values per borrower. `total_observed_months` is the span
between those endpoints plus one; it is not a count of non-missing monthly
rows and does not check for gaps.

## PD model

The model uses income, age, employment tenure, and estimated EAD as numeric
features. Income type, education, housing, car ownership, and realty ownership
are categorical features. Numeric missing values are median-imputed and
standardized; categorical missing values are most-frequent-imputed and
one-hot encoded, with unseen categories ignored.

The classifier is a 150-tree `RandomForestClassifier` with maximum depth 8,
balanced class weights, and random seed 42. The code creates a stratified
random 80/20 train/test split, prints a classification report and ROC AUC, then
scores all borrower rows and saves `predicted_pd`. It does not calibrate the
probabilities or persist a separate evaluation report.

**Configuration/code difference:** `config/unit_economics.yaml` says
`model.test_size: 0.25`, but the current model script hard-codes
`test_size=0.2`. The script also hard-codes `random_state=42` rather than
reading `model.random_seed`.

## Expected loss and collections policy

The simulator reads the configured LGD (0.75) and calculates:

```text
expected_loss_inr = predicted_pd * estimated_ead_inr * LGD
expected_recovery_lift_inr = expected_loss_inr * recovery_lift_pct
net_benefit_inr = expected_recovery_lift_inr - cost_inr
```

It evaluates every configured tier for every borrower and recommends the tier
with the greatest net benefit. Because No Action has zero cost and zero lift,
it is the natural choice when all outreach actions have negative net benefit.
The grouped export's `total_recovery_inr` represents the modeled incremental
recovery lift, not total collections or gross cash recovered.

Configured illustrative assumptions:

| Tier key | Action | Cost per borrower (INR) | Recovery lift |
|---|---|---:|---:|
| `tier_0_no_action` | Self-cure / no outreach | 0 | 0% |
| `tier_1_digital_nudge` | WhatsApp / IVR reminder | 15 | 6% |
| `tier_2_tele_calling` | Soft tele-calling | 120 | 14% |
| `tier_3_field_visit` | Field agent visit | 650 | 26% |

These are assumptions from `config/unit_economics.yaml`, not observed causal
effects or approved operating costs. The output is sensitive to PD, EAD, LGD,
cost, and recovery-lift assumptions.

## Important limitations

- The model target uses the maximum observed delinquency over available
  history, while the split is random rather than time-based.
- The configured 24-month MOB window is not applied in the current warehouse
  or risk-export SQL.
- The data-quality SQL files are separate checks; `run_pipeline.py` does not
  execute them.
- There is no explicit deduplication, outlier removal, or row-level missing
  data audit in the ingestion SQL. Missing-value handling occurs in the model
  preprocessing pipeline only.
- The category-level chart is descriptive and should not be read as a causal
  effect.
- Collections results are scenario estimates. Validate assumptions, model
  performance, fairness, customer impact, and operational constraints before
  any real-world use.