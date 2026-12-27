WITH dim_borrower AS (
    SELECT *
    FROM read_parquet('./CreditPulse-Risk-Collections/data/processed/dim_borrower.parquet')
),
dim_origination_cohort AS (
    SELECT *
    FROM read_parquet('./CreditPulse-Risk-Collections/data/processed/dim_origination_cohort.parquet')
)
SELECT
    (
        SELECT COUNT(*)
        FROM dim_borrower AS borrower
        WHERE NOT EXISTS (
            SELECT 1
            FROM dim_origination_cohort AS cohort
            WHERE cohort.borrower_id = borrower.borrower_id
        )
    ) AS applications_without_credit_history,
    (
        SELECT COUNT(*)
        FROM dim_origination_cohort AS cohort
        WHERE NOT EXISTS (
            SELECT 1
            FROM dim_borrower AS borrower
            WHERE borrower.borrower_id = cohort.borrower_id
        )
    ) AS credit_accounts_without_borrower_profile;
