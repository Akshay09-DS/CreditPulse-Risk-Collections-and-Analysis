"""Run the CreditPulse analytics pipeline in dependency order."""

from importlib import import_module


PIPELINE_STEPS = (
    "01_ingest_and_build_warehouse",
    "02_run_sql_analytics",
    "03_train_pd_scorecard",
    "04_collections_roi_simulator",
    "05_generate_charts",
)


def main() -> None:
    for step in PIPELINE_STEPS:
        print(f"Running {step}...")
        import_module(f"src.{step}").main()


if __name__ == "__main__":
    main()