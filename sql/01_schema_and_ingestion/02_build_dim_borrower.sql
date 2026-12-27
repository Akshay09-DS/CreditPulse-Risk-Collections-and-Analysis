-- Build the borrower dimension from the exported application records.
CREATE OR REPLACE TABLE dim_borrower AS
SELECT
    ID AS borrower_id,
    AMT_INCOME_TOTAL, 
    NAME_INCOME_TYPE, 
    NAME_EDUCATION_TYPE, 
    NAME_HOUSING_TYPE, 
    FLAG_OWN_CAR, 
    FLAG_OWN_REALTY,
    OCCUPATION_TYPE,
    ROUND(ABS(DAYS_BIRTH) / 365.25, 1) AS age_years,
    CASE
        WHEN DAYS_EMPLOYED > 0 THEN 0
        ELSE ROUND(ABS(DAYS_EMPLOYED) / 365.25, 1)
    END AS employment_years,
    LEAST(
        350000,
        GREATEST(
            25000,
            (AMT_INCOME_TOTAL / 12.0) * 2.5
        )
    ) AS estimated_ead_inr
FROM read_parquet('CreditPulse-Risk-Collections/data/processed/raw_applications.parquet');

COPY dim_borrower
TO 'CreditPulse-Risk-Collections/data/processed/dim_borrower.parquet'
(FORMAT PARQUET);