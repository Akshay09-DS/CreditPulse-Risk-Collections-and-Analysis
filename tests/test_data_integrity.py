from pathlib import Path

import duckdb
import pytest


DATABASE_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
    / "creditpulse.duckdb"
)


@pytest.fixture(scope="module")
def connection():
    con = duckdb.connect(str(DATABASE_PATH), read_only=True)
    try:
        yield con
    finally:
        con.close()


def test_fact_monthly_loan_perf_row_count_and_mob(connection):
    row_count, invalid_mob_count = connection.execute(
        """
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE mob < 0 OR mob IS NULL)
        FROM fact_monthly_loan_perf
        """
    ).fetchone()

    assert row_count == 1_048_575
    assert invalid_mob_count == 0


def test_dim_borrower_ranges(connection):
    negative_employment_count, negative_age_count, invalid_ead_count = (
        connection.execute(
            """
            SELECT
                COUNT(*) FILTER (WHERE employment_years < 0),
                COUNT(*) FILTER (WHERE age_years < 0),
                COUNT(*) FILTER (
                    WHERE estimated_ead_inr IS NULL
                       OR estimated_ead_inr NOT BETWEEN 25000 AND 350000
                )
            FROM dim_borrower
            """
        ).fetchone()
    )

    assert negative_employment_count == 0
    assert negative_age_count == 0
    assert invalid_ead_count == 0


def test_severe_default_is_also_bad_default(connection):
    invalid_flag_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM fact_monthly_loan_perf
        WHERE is_dpd60_bad < is_dpd90_severe
           OR is_dpd60_bad IS NULL
           OR is_dpd90_severe IS NULL
        """
    ).fetchone()[0]

    assert invalid_flag_count == 0