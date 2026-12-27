"""Generate portfolio risk and collections ROI charts."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    exports_directory = PROJECT_ROOT / "data" / "exports"
    charts_directory = PROJECT_ROOT / "assets" / "charts"
    charts_directory.mkdir(parents=True, exist_ok=True)

    income_summary = pd.read_csv(exports_directory / "income_risk_summary.csv")
    scored_borrowers = pd.read_csv(exports_directory / "scored_borrowers.csv")
    collections_summary = pd.read_csv(
        exports_directory / "collections_policy_summary.csv"
    )

    sns.set_theme(style="whitegrid")

    income_order = income_summary.sort_values(
        "bad_rate_pct", ascending=False
    )["NAME_INCOME_TYPE"]
    figure, axis = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=income_summary,
        x="NAME_INCOME_TYPE",
        y="bad_rate_pct",
        order=income_order,
        errorbar=None,
        ax=axis,
    )
    axis.set(
        title="Bad Rate by Income Type",
        xlabel="Income type",
        ylabel="Bad rate (%)",
    )
    axis.tick_params(axis="x", labelrotation=30)
    figure.tight_layout()
    figure.savefig(charts_directory / "01_income_bad_rate.png", dpi=300)
    plt.close(figure)

    figure, axes = plt.subplots(1, 2, figsize=(14, 6))
    sns.histplot(
        data=scored_borrowers,
        x="predicted_pd",
        hue="is_bad",
        bins=30,
        element="step",
        stat="density",
        common_norm=False,
        ax=axes[0],
    )
    axes[0].set(
        title="Predicted PD by Borrower Outcome",
        xlabel="Predicted probability of default",
        ylabel="Density",
    )

    tier_order = collections_summary.sort_values(
        "total_net_benefit_inr", ascending=False
    )["recommended_tier"]
    sns.barplot(
        data=collections_summary,
        x="recommended_tier",
        y="total_net_benefit_inr",
        order=tier_order,
        errorbar=None,
        ax=axes[1],
    )
    axes[1].set(
        title="Collections Policy Net Benefit",
        xlabel="Recommended tier",
        ylabel="Total net benefit (INR)",
    )
    axes[1].tick_params(axis="x", labelrotation=30)

    figure.tight_layout()
    figure.savefig(charts_directory / "02_pd_and_collections_roi.png", dpi=300)
    plt.close(figure)
    print(f"Saved charts to {charts_directory}")


if __name__ == "__main__":
    main()