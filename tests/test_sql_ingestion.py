import tempfile
import unittest
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class SqlIngestionTests(unittest.TestCase):
    def test_build_dim_borrower(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            parquet_path = Path(temp_dir) / "raw_applications.parquet"
            con = duckdb.connect()
            con.execute(
                """
                CREATE TABLE sample AS
                SELECT
                    1 AS ID,
                    -9125 AS DAYS_BIRTH,
                    -1000 AS DAYS_EMPLOYED,
                    120000 AS AMT_INCOME_TOTAL
                """
            )
            con.execute(
                f"COPY sample TO '{parquet_path.as_posix()}' (FORMAT PARQUET)"
            )

            sql_path = PROJECT_ROOT / "sql/01_schema_and_ingestion/02_build_dim_borrower.sql"
            sql = sql_path.read_text(encoding="utf-8").replace(
                "data/processed/raw_applications.parquet",
                parquet_path.as_posix(),
            ).replace(
                "data/processed/dim_borrower.parquet",
                (Path(temp_dir) / "dim_borrower.parquet").as_posix(),
            )
            con.execute(sql)

            row = con.execute(
                """
                SELECT borrower_id, age_years, employment_years, estimated_ead_inr
                FROM dim_borrower
                """
            ).fetchone()

            self.assertEqual(row, (1, 25.0, 0.0, 25000.0))
