SELECT
    status,
    COUNT(*) AS row_count,
    COUNT(DISTINCT borrower_id) AS unique_borrowers,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percent_share
FROM read_parquet(
    './CreditPulse-Risk-Collections/data/processed/fact_monthly_loan_perf.parquet'
)
GROUP BY status
ORDER BY status;
