-- Build a monthly credit-performance fact with borrower and cohort attributes.
CREATE OR REPLACE TABLE fact_monthly_loan_perf AS
SELECT
    c.ID AS borrower_id,
    c.MONTHS_BALANCE,
    c.STATUS AS status,
    c.MONTHS_BALANCE - o.origination_month AS mob,
    CASE
        WHEN c.STATUS IN ('2', '3', '4', '5') THEN 1
        ELSE 0
    END AS is_dpd60_bad,
    CASE
        WHEN c.STATUS IN ('3', '4', '5') THEN 1
        ELSE 0
    END AS is_dpd90_severe,
    b.AMT_INCOME_TOTAL,
    b.NAME_INCOME_TYPE,
    b.NAME_EDUCATION_TYPE,
    b.NAME_HOUSING_TYPE,
    b.FLAG_OWN_CAR,
    b.FLAG_OWN_REALTY,
    b.OCCUPATION_TYPE,
    b.age_years,
    b.employment_years,
    b.estimated_ead_inr
FROM read_parquet(
    'CreditPulse-Risk-Collections/data/processed/raw_credit_records.parquet'
) AS c
LEFT JOIN read_parquet(
    'CreditPulse-Risk-Collections/data/processed/dim_origination_cohort.parquet'
) AS o
    ON c.ID = o.borrower_id
LEFT JOIN read_parquet(
    'CreditPulse-Risk-Collections/data/processed/dim_borrower.parquet'
) AS b
    ON c.ID = b.borrower_id;

COPY fact_monthly_loan_perf
TO 'CreditPulse-Risk-Collections/data/processed/fact_monthly_loan_perf.parquet'
(FORMAT PARQUET);