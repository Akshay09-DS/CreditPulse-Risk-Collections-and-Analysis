-- Load the application and credit-history CSV files into DuckDB tables.
CREATE OR REPLACE TABLE raw_applications AS
SELECT *
FROM read_csv_auto(
    'data/raw/application_record.csv',
    header = true
);

CREATE OR REPLACE TABLE raw_credit_records AS
SELECT *
FROM read_csv_auto(
    'data/raw/credit_record.csv',
    header = true
);

-- Persist raw inputs as Parquet for repeatable downstream SQL queries.
COPY raw_applications
TO 'data/processed/raw_applications.parquet'
(FORMAT PARQUET);

COPY raw_credit_records
TO 'data/processed/raw_credit_records.parquet'
(FORMAT PARQUET);

