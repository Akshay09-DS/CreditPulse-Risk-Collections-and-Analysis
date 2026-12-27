# CreditPulse Data Dictionary

**Reviewed:** 2026-12-27  
Names below follow the current CSV and SQL output schemas. Raw source files are
local inputs and are not reproduced in this document.

## Raw CSV inputs

### `data/raw/application_record.csv`

| Column | Meaning |
|---|---|
| `ID` | Borrower identifier; becomes `borrower_id` in derived tables. |
| `CODE_GENDER` | Source gender code. |
| `FLAG_OWN_CAR`, `FLAG_OWN_REALTY` | Source car and property ownership flags. |
| `CNT_CHILDREN`, `CNT_FAM_MEMBERS` | Household counts. |
| `AMT_INCOME_TOTAL` | Annual income amount as supplied by the source. |
| `NAME_INCOME_TYPE`, `NAME_EDUCATION_TYPE`, `NAME_FAMILY_STATUS`, `NAME_HOUSING_TYPE`, `OCCUPATION_TYPE` | Source borrower-category fields. |
| `DAYS_BIRTH`, `DAYS_EMPLOYED` | Source age and employment durations in days. |
| `FLAG_MOBIL`, `FLAG_WORK_PHONE`, `FLAG_PHONE`, `FLAG_EMAIL` | Source contact/phone availability flags. |

### `data/raw/credit_record.csv`

| Column | Meaning |
|---|---|
| `ID` | Borrower identifier linking history to application records. |
| `MONTHS_BALANCE` | Month index for the credit-history observation. |
| `STATUS` | Source monthly account status; codes `2`-`5` are treated as 60+ DPD. |

## Warehouse tables

| Table | Grain | Fields |
|---|---|---|
| `raw_applications` | One source application row | All columns in `application_record.csv`, inferred by DuckDB. |
| `raw_credit_records` | One source monthly history row | All columns in `credit_record.csv`, inferred by DuckDB. |
| `dim_borrower` | One application row | `borrower_id`, `AMT_INCOME_TOTAL`, `NAME_INCOME_TYPE`, `NAME_EDUCATION_TYPE`, `NAME_HOUSING_TYPE`, `FLAG_OWN_CAR`, `FLAG_OWN_REALTY`, `OCCUPATION_TYPE`, `age_years`, `employment_years`, `estimated_ead_inr`. |
| `dim_origination_cohort` | One borrower with history | `borrower_id`, `origination_month` (minimum month index), `latest_month` (maximum month index), `total_observed_months` (endpoint span plus one). |
| `fact_monthly_loan_perf` | One monthly history record | `borrower_id`, `MONTHS_BALANCE`, `status`, `mob`, `is_dpd60_bad`, `is_dpd90_severe`, `AMT_INCOME_TOTAL`, `NAME_INCOME_TYPE`, `NAME_EDUCATION_TYPE`, `NAME_HOUSING_TYPE`, `FLAG_OWN_CAR`, `FLAG_OWN_REALTY`, `OCCUPATION_TYPE`, `age_years`, `employment_years`, `estimated_ead_inr`. |

The fact table is enriched with borrower and cohort attributes using left joins.
The SQL materializes those attributes in the fact rows; this is not a strictly
normalized star-schema fact containing only dimension keys and measures.

## CSV exports

### `data/exports/income_risk_summary.csv`

| Column | Meaning |
|---|---|
| `NAME_INCOME_TYPE` | Borrower income category. |
| `borrower_count` | Distinct borrower-level rows in the category. |
| `bad_count` | Borrowers with any observed 60+ DPD status. |
| `bad_rate_pct` | `bad_count / borrower_count * 100`, rounded to two decimals. |
| `total_ead_inr` | Sum of borrower-level estimated EAD in INR. |

### `data/exports/borrower_risk_table.csv`

One row per borrower included in model input. It contains:
`borrower_id`, `income`, `income_type`, `education`, `housing`, `own_car`,
`own_realty`, `age_years`, `employment_years`, `estimated_ead_inr`, and
`is_bad`. `is_bad` is the target label; it is not an input feature.

### `data/exports/scored_borrowers.csv`

Contains the borrower risk table fields plus `predicted_pd`, the model's
estimated probability of the positive (`is_bad=1`) class.

### `data/exports/collections_policy_summary.csv`

| Column | Meaning |
|---|---|
| `recommended_tier` | Config key of the best-value tier for selected borrowers. |
| `borrower_count` | Number of borrowers assigned to the tier. |
| `total_cost_inr` | Sum of configured tier cost per assigned borrower. |
| `total_recovery_inr` | Sum of expected loss multiplied by the tier's recovery lift. |
| `total_net_benefit_inr` | Sum of modeled recovery lift less intervention cost. |

The export contains only tiers selected for at least one borrower; it does not
add zero-count rows for unselected tiers.

## Chart files

- `assets/charts/01_income_bad_rate.png`: `bad_rate_pct` by `NAME_INCOME_TYPE`.
- `assets/charts/02_pd_and_collections_roi.png`: predicted-PD histograms by
  `is_bad` alongside total net benefit by `recommended_tier`.