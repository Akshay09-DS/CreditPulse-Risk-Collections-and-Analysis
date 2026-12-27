import unittest
from importlib import import_module

import pandas as pd

from src.config_loader import load_config


build_policy_summary = import_module(
    "src.04_collections_roi_simulator"
).build_policy_summary


class CollectionsExpectedValueTests(unittest.TestCase):
    def test_selects_best_tier_per_borrower_and_aggregates(self):
        scored_borrowers = pd.DataFrame(
            {
                "predicted_pd": [0.01, 0.8],
                "estimated_ead_inr": [25_000, 30_000],
            }
        )

        summary = build_policy_summary(scored_borrowers, load_config())
        results = summary.set_index("recommended_tier")

        self.assertEqual(results.loc["tier_0_no_action", "borrower_count"], 1)
        self.assertEqual(results.loc["tier_3_field_visit", "borrower_count"], 1)
        self.assertEqual(results.loc["tier_0_no_action", "total_cost_inr"], 0)
        self.assertEqual(results.loc["tier_0_no_action", "total_recovery_inr"], 0)
        self.assertAlmostEqual(
            results.loc["tier_3_field_visit", "total_recovery_inr"], 4_680
        )
        self.assertAlmostEqual(
            results.loc["tier_3_field_visit", "total_net_benefit_inr"], 4_030
        )


if __name__ == "__main__":
    unittest.main()
