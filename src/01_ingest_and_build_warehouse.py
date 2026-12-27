"""Build the DuckDB warehouse by executing the ingestion SQL scripts."""

from contextlib import closing
from pathlib import Path

import duckdb

try:
    from src.config_loader import load_config
except ImportError:
    from config_loader import load_config


TABLES_BY_SCRIPT = {
    "01_load_raw_to_parquet.sql": ("raw_applications", "raw_credit_records"),
    "02_build_dim_borrower.sql": ("dim_borrower",),
    "03_build_dim_origination_cohort.sql": ("dim_origination_cohort",),
    "04_build_fact_monthly_loan_perf.sql": ("fact_monthly_loan_perf",),
}


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    config = load_config()
    database_path = project_root / config["paths"]["duckdb_path"]
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists() and database_path.stat().st_size == 0:
        database_path.unlink()

    sql_directory = project_root / "sql" / "01_schema_and_ingestion"
    sql_files = sorted(sql_directory.glob("*.sql"))

    with closing(duckdb.connect(str(database_path))) as connection:
        for sql_file in sql_files:
            sql = sql_file.read_text(encoding="utf-8")
            project_path = project_root.as_posix()
            sql = sql.replace(
                f"'{project_root.name}/data/",
                f"'{project_path}/data/",
            )
            sql = sql.replace("'data/", f"'{project_path}/data/")

            connection.execute(sql)
            print(f"{sql_file.name}:")
            for table_name in TABLES_BY_SCRIPT.get(sql_file.name, ()):
                row_count = connection.execute(
                    f"SELECT COUNT(*) FROM {table_name}"
                ).fetchone()[0]
                print(f"  {table_name}: {row_count:,} rows")


if __name__ == "__main__":
    main()