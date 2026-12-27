WITH borrower_level AS (
    SELECT
        borrower_id,
        NAME_INCOME_TYPE,
        MAX(estimated_ead_inr) AS estimated_ead_inr,
        MAX(is_dpd60_bad) AS is_bad
    FROM read_parquet(
        './CreditPulse-Risk-Collections/data/processed/fact_monthly_loan_perf.parquet'
    )
    WHERE estimated_ead_inr IS NOT NULL
    GROUP BY borrower_id, NAME_INCOME_TYPE
)
SELECT
    NAME_INCOME_TYPE,
    COUNT(*) AS borrower_count,
    SUM(is_bad) AS bad_count,
    ROUND(SUM(is_bad) * 100.0 / NULLIF(COUNT(*), 0), 2) AS bad_rate_pct,
    SUM(estimated_ead_inr) AS total_ead_inr
FROM borrower_level
GROUP BY NAME_INCOME_TYPE
ORDER BY bad_rate_pct DESC;
