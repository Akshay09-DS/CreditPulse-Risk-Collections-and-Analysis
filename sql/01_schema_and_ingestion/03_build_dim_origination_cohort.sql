-- Summarize each borrower's observed credit-history window.
CREATE OR REPLACE TABLE dim_origination_cohort AS
SELECT
    ID AS borrower_id,
    MIN(MONTHS_BALANCE) AS origination_month,
    MAX(MONTHS_BALANCE) AS latest_month,
    MAX(MONTHS_BALANCE) - MIN(MONTHS_BALANCE) + 1 AS total_observed_months
FROM read_parquet(
    'CreditPulse-Risk-Collections/data/processed/raw_credit_records.parquet'
)
GROUP BY ID;

COPY dim_origination_cohort
TO 'CreditPulse-Risk-Collections/data/processed/dim_origination_cohort.parquet'
(FORMAT PARQUET);