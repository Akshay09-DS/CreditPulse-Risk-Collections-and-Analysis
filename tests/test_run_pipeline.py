from types import SimpleNamespace
from unittest.mock import patch

import run_pipeline


def test_pipeline_runs_all_stages_in_order():
    called_steps = []

    def fake_import(module_name):
        called_steps.append(module_name)
        return SimpleNamespace(main=lambda: None)

    with patch("run_pipeline.import_module", side_effect=fake_import):
        run_pipeline.main()

    assert called_steps == [
        f"src.{step}" for step in run_pipeline.PIPELINE_STEPS
    ]
