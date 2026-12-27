"""Choose collections actions by expected net benefit and summarize the policy."""

from pathlib import Path
from typing import Any

import pandas as pd

try:
    from src.config_loader import load_config
except ModuleNotFoundError:
    from config_loader import load_config


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def build_policy_summary(
    scored_borrowers: pd.DataFrame, config: dict[str, Any]
) -> pd.DataFrame:
    """Select the highest-value collections tier for each borrower."""
    tiers = config["collections_tiers"]
    lgd = config["portfolio_economics"]["loss_given_default_lgd"]

    borrowers = scored_borrowers.copy()
    borrowers["expected_loss_inr"] = (
        borrowers["predicted_pd"] * borrowers["estimated_ead_inr"] * lgd
    )

    net_benefits = pd.DataFrame(
        {
            tier_name: borrowers["expected_loss_inr"] * tier["recovery_lift_pct"]
            - tier["cost_inr"]
            for tier_name, tier in tiers.items()
        },
        index=borrowers.index,
    )
    borrowers["recommended_tier"] = net_benefits.idxmax(axis=1)
    borrowers["total_cost_inr"] = borrowers["recommended_tier"].map(
        {tier_name: tier["cost_inr"] for tier_name, tier in tiers.items()}
    )
    borrowers["total_recovery_inr"] = borrowers["expected_loss_inr"] * borrowers[
        "recommended_tier"
    ].map({tier_name: tier["recovery_lift_pct"] for tier_name, tier in tiers.items()})
    borrowers["total_net_benefit_inr"] = net_benefits.max(axis=1)

    return (
        borrowers.groupby("recommended_tier", as_index=False, sort=False)
        .agg(
            borrower_count=("recommended_tier", "size"),
            total_cost_inr=("total_cost_inr", "sum"),
            total_recovery_inr=("total_recovery_inr", "sum"),
            total_net_benefit_inr=("total_net_benefit_inr", "sum"),
        )
    )


def main() -> None:
    config = load_config()
    exports_directory = PROJECT_ROOT / "data" / "exports"
    input_path = exports_directory / "scored_borrowers.csv"
    output_path = exports_directory / "collections_policy_summary.csv"

    scored_borrowers = pd.read_csv(input_path)
    summary = build_policy_summary(scored_borrowers, config)

    exports_directory.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_path, index=False)
    print(summary.to_string(index=False))
    print(f"Saved collections policy summary to {output_path}")


if __name__ == "__main__":
    main()
