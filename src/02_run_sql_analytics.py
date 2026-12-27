"""Run available risk analytics queries and export their results as CSV files."""

from contextlib import closing
from importlib import import_module
from pathlib import Path
import sys

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
load_config = import_module("src.config_loader").load_config


ANALYTICS_EXPORTS = {
    "01_income_and_tenure_risk_tiers.sql.sql": "income_risk_summary.csv",
    "02_expected_credit_loss_inputs.sql.sql": "borrower_risk_table.csv",
}


def main() -> None:
    project_root = PROJECT_ROOT
    config = load_config()
    database_path = project_root / config["paths"]["duckdb_path"]
    exports_directory = project_root / config["paths"]["exports_dir"]
    sql_directory = project_root / "sql" / "03_risk_analytics"

    exports_directory.mkdir(parents=True, exist_ok=True)

    with closing(duckdb.connect(str(database_path), read_only=True)) as connection:
        for sql_filename, csv_filename in ANALYTICS_EXPORTS.items():
            sql_path = sql_directory / sql_filename
            sql = sql_path.read_text(encoding="utf-8").replace(
                "'./CreditPulse-Risk-Collections/",
                f"'{project_root.as_posix()}/",
            )
            dataframe = connection.execute(sql).df()
            export_path = exports_directory / csv_filename
            dataframe.to_csv(export_path, index=False)
            print(f"{sql_filename}: {len(dataframe):,} rows -> {export_path}")


if __name__ == "__main__":
    main()