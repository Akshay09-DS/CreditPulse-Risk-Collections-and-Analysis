WITH cohort_bands AS (
    SELECT
        CASE
            WHEN total_observed_months < 6 THEN '<6'
            WHEN total_observed_months < 12 THEN '6-11'
            ELSE '12+'
        END AS observed_month_band
    FROM read_parquet(
        './CreditPulse-Risk-Collections/data/processed/dim_origination_cohort.parquet'
    )
)
SELECT
    observed_month_band,
    COUNT(*) AS borrower_count
FROM cohort_bands
GROUP BY observed_month_band
ORDER BY CASE observed_month_band
    WHEN '<6' THEN 1
    WHEN '6-11' THEN 2
    ELSE 3
END;
