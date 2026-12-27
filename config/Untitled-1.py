
import duckdb

con = duckdb.connect()
app = "CreditPulse-Risk-Collections/data/raw/application_record.csv"
cred = "CreditPulse-Risk-Collections/data/raw/credit_record.csv"

print("=== ROW COUNTS & DISTINCT IDS ===")
print(con.execute(f"""
    SELECT 'application_record' AS table_name, COUNT(*) AS rows, COUNT(DISTINCT ID) AS distinct_ids FROM read_csv_auto('{app}')
    UNION ALL
    SELECT 'credit_record' AS table_name, COUNT(*) AS rows, COUNT(DISTINCT ID) AS distinct_ids FROM read_csv_auto('{cred}')
""").df().to_string(index=False))

print("\n=== ID OVERLAP (INNER JOIN) ===")
print(con.execute(f"""
    SELECT COUNT(DISTINCT a.ID) AS matched_ids
    FROM read_csv_auto('{app}') a
    INNER JOIN (SELECT DISTINCT ID FROM read_csv_auto('{cred}')) c ON a.ID = c.ID
""").df().to_string(index=False))

print("\n=== CREDIT STATUS CODES ===")
print(con.execute(f"""
    SELECT STATUS, COUNT(*) AS cnt
    FROM read_csv_auto('{cred}')
    GROUP BY STATUS
    ORDER BY STATUS
""").df().to_string(index=False))

print("\n=== POSITIVE DAYS_EMPLOYED SENTINELS ===")
print(con.execute(f"""
    SELECT DAYS_EMPLOYED, COUNT(*) AS cnt
    FROM read_csv_auto('{app}')
    WHERE DAYS_EMPLOYED > 0
    GROUP BY DAYS_EMPLOYED
""").df().to_string(index=False))

