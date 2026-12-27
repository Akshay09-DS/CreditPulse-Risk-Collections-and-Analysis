# Data Preparation and Audit Log

**Updated:** 2026-12-27  
**Scope:** Transformations visible in the current SQL and Python pipeline.
This is not a claim that every optional data-quality query has passed.

## Current local warehouse snapshot

Counts below were read from the local DuckDB warehouse and exports while
preparing this log. They are a point-in-time snapshot; rerunning the pipeline
replaces generated tables and exports.

| Stage/table or export | Rows |
|---|---:|
| `raw_applications` | 438,557 |
| `raw_credit_records` | 1,048,575 |
| `dim_borrower` | 438,557 |
| `dim_origination_cohort` | 45,985 |
| `fact_monthly_loan_perf` | 1,048,575 |
| `borrower_risk_table.csv` | 36,457 |
| `scored_borrowers.csv` | 36,457 |

Observed monthly status counts in the local fact table:

| Status | Rows |
|---|---:|
| `0` | 383,120 |
| `1` | 11,090 |
| `2` | 868 |
| `3` | 320 |
| `4` | 223 |
| `5` | 1,693 |
| `C` | 442,031 |
| `X` | 209,230 |

These counts describe the current local inputs, not guaranteed counts for a
future dataset or run. The collections summary is also regenerated from model
scores and configured assumptions; its tier counts can change.

## Transformations applied

1. **CSV ingestion:** DuckDB `read_csv_auto` infers column types and loads
   application and credit-history CSVs. The loaded tables are persisted as
   Parquet in `data/processed/`.
2. **Borrower features:** `ID` is renamed `borrower_id`; age and employment
   duration are converted from days to years and rounded to one decimal.
   Positive `DAYS_EMPLOYED` values become zero. EAD is monthly income times
   2.5, bounded between INR 25,000 and INR 350,000.
3. **History cohort:** Per borrower, the SQL records the minimum and maximum
   month indexes and their inclusive span. It does not fill missing months.
4. **Monthly fact:** Credit history is left-joined to the cohort and borrower
   tables. Statuses `2`-`5` set `is_dpd60_bad`; statuses `3`-`5` set
   `is_dpd90_severe`. Other statuses, including `C` and `X`, are assigned zero
   by these flags.
5. **Borrower-level risk rows:** The risk query groups monthly records by
   borrower. `MAX(is_dpd60_bad)` creates the ever-bad label. Borrowers with
   null EAD are excluded. Application attributes are selected with `ANY_VALUE`.
6. **Model preprocessing:** Numeric feature nulls are median-imputed;
   categorical feature nulls use the most frequent value. These imputers are
   fitted as part of the model pipeline. This does not alter the exported
   borrower risk table.
7. **Collections summary:** For each borrower the simulator evaluates all
   configured tiers, selects maximum net benefit, then aggregates selected
   borrowers by tier.

## Checks and gaps

- The SQL folder contains orphan/duplicate, status-distribution, and
  right-censoring queries. These are not invoked by `run_pipeline.py`; no
  pass/fail results for those checks are asserted here.
- The ingestion SQL does not deduplicate records or explicitly reject nulls.
- No explicit outlier filtering, imputation of warehouse fields, or
  month-gap completion is performed before the borrower-level exports.
- The model uses a randomized stratified split, and the source query does not
  specify row order. A fixed random seed alone therefore does not guarantee
  the same borrower split if upstream row order changes.
- The configuration declares a 25% test split and a 24-month MOB window, but
  the current model script uses a hard-coded 20% split and the current risk
  queries do not filter to the configured MOB window.

## Re-running this audit

Run `python run_pipeline.py` from the project directory, then refresh the row
counts and status counts above from the rebuilt DuckDB database and exports.
Do not record checks as passed unless their SQL was actually executed and its
results reviewed.