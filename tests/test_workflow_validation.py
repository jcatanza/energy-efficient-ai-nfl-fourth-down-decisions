import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "checkpoint7" / "evaluation" / "evaluate_system.py"
SPEC_PATH = ROOT / "checkpoint7" / "evaluation" / "evaluation_spec.json"
SPEC = importlib.util.spec_from_file_location("workflow_evaluation", MODULE_PATH)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class WorkflowEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    def rows(self):
        return [
            {
                "model_id": "qwen/qwen-2.5-7b-instruct",
                "case_id": "c01",
                "condition": "full",
                "seed": "1",
                "outcome": "ok",
                "chosen": "field_goal",
                "best": "field_goal",
                "deficit_pp": 0.0,
                "worst_pp": 0.8,
            },
            {
                "model_id": "qwen/qwen-2.5-7b-instruct",
                "case_id": "c01",
                "condition": "full",
                "seed": "2",
                "outcome": "invalid_json",
                "chosen": "",
                "best": "field_goal",
                "deficit_pp": None,
                "worst_pp": 0.8,
            },
            {
                "model_id": "qwen/qwen-2.5-7b-instruct",
                "case_id": "c02",
                "condition": "full",
                "seed": "1",
                "outcome": "ok",
                "chosen": "punt",
                "best": "punt",
                "deficit_pp": 0.0,
                "worst_pp": 6.0,
            },
        ]

    def test_invalid_reply_uses_worst_action_and_fails_validity_gate(self):
        result = module.evaluate(self.rows(), self.spec)
        summary = result["summaries"][0]
        self.assertAlmostEqual(summary["mean_deficit_pp_strict"], 0.8 / 3)
        self.assertAlmostEqual(summary["valid_rate"], 2 / 3)
        self.assertFalse(summary["response_reliability_gate"])
        self.assertTrue(summary["numeric_use_gate"])

    def test_repeat_agreement_treats_invalid_as_an_outcome(self):
        self.assertAlmostEqual(module.repeat_agreement(self.rows()), 0.75)

    def test_failed_response_gate_excludes_model_from_threshold_table(self):
        result = module.evaluate(self.rows(), self.spec)
        full = [
            row
            for row in result["threshold_sensitivity"]
            if row["condition"] == "full"
        ]
        self.assertTrue(full)
        self.assertTrue(all(row["smallest_passing_model"] is None for row in full))

    def test_csv_loader_parses_blank_deficit(self):
        path = ROOT / "tests" / "fixtures" / "workflow_invalid_call.csv"
        row = module.load_calls(path)[0]
        self.assertIsNone(row["deficit_pp"])
        self.assertEqual(row["worst_pp"], 4.2)

    def test_default_input_is_the_200_play_score_file(self):
        self.assertEqual(module.DEFAULT_CALLS.name, "scored_calls_200.csv")
        self.assertTrue(module.DEFAULT_CALLS.is_file())


if __name__ == "__main__":
    unittest.main()
