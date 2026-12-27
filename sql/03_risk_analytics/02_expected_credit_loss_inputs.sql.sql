SELECT
    borrower_id,
    ANY_VALUE(AMT_INCOME_TOTAL) AS income,
    ANY_VALUE(NAME_INCOME_TYPE) AS income_type,
    ANY_VALUE(NAME_EDUCATION_TYPE) AS education,
    ANY_VALUE(NAME_HOUSING_TYPE) AS housing,
    ANY_VALUE(FLAG_OWN_CAR) AS own_car,
    ANY_VALUE(FLAG_OWN_REALTY) AS own_realty,
    ANY_VALUE(age_years) AS age_years,
    ANY_VALUE(employment_years) AS employment_years,
    MAX(estimated_ead_inr) AS estimated_ead_inr,
    MAX(is_dpd60_bad) AS is_bad
FROM './CreditPulse-Risk-Collections/data/processed/fact_monthly_loan_perf.parquet'
WHERE estimated_ead_inr IS NOT NULL
GROUP BY borrower_id;