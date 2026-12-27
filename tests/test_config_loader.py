import os
import tempfile
import unittest

from src.config_loader import load_config


class ConfigLoaderTests(unittest.TestCase):
    def test_loads_project_config_independent_of_current_directory(self):
        original_directory = os.getcwd()
        try:
            os.chdir(tempfile.gettempdir())
            config = load_config()
        finally:
            os.chdir(original_directory)

        self.assertIn("paths", config)
        self.assertIn("portfolio_economics", config)
        self.assertIn("delinquency_rules", config)
        self.assertIn("collections_tiers", config)
        self.assertEqual(config["portfolio_economics"]["loss_given_default_lgd"], 0.75)
        self.assertEqual(config["delinquency_rules"]["bad_status_codes"], ["2", "3", "4", "5"])
