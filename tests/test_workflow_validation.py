import importlib.util
import json
import tempfile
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
        self.games = {"c01": "game-a", "c02": "game-b"}

    @staticmethod
    def range_fn(values, games):
        values = list(values)
        value = sum(values) / len(values)
        return value, value - 0.1, value + 0.1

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
        result = module.evaluate(
            self.rows(), self.spec, self.games, self.range_fn,
            {"qwen/qwen-2.5-7b-instruct": 7.6}, 2.57
        )
        summary = result["summaries"][0]
        self.assertAlmostEqual(summary["mean_deficit_pp_strict"], 0.8 / 3)
        self.assertAlmostEqual(summary["valid_rate"], 2 / 3)
        self.assertFalse(summary["response_reliability_gate"])
        self.assertTrue(summary["numeric_use_gate"])
        self.assertAlmostEqual(summary["valid_deficit_95_hi_pp"], 0.1)
        self.assertAlmostEqual(summary["strict_deficit_95_hi_pp"], 0.8 / 3 + 0.1)

    def test_repeat_agreement_treats_invalid_as_an_outcome(self):
        self.assertAlmostEqual(module.repeat_agreement(self.rows()), 0.75)

    def test_failed_response_gate_excludes_model_from_threshold_table(self):
        result = module.evaluate(
            self.rows(), self.spec, self.games, self.range_fn,
            {"qwen/qwen-2.5-7b-instruct": 7.6}, 2.57
        )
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

    def test_reliability_uses_upper_range_not_mean(self):
        def straddling_range(values, games):
            return 0.95, 0.70, 1.20

        result = module.evaluate(
            self.rows(), self.spec, self.games, straddling_range,
            {"qwen/qwen-2.5-7b-instruct": 7.6}, 2.57
        )
        summary = result["summaries"][0]
        self.assertFalse(summary["below_primary_critical_value"])
        full_at_one = next(
            row
            for row in result["threshold_sensitivity"]
            if row["condition"] == "full" and row["critical_value_pp"] == 1.0
        )
        self.assertIsNone(full_at_one["smallest_passing_model"])

    def test_threshold_gate_uses_strict_range_for_invalid_replies(self):
        def range_from_values(values, games):
            value = sum(values) / len(values)
            return value, value, value

        rows = self.rows()
        rows[1]["worst_pp"] = 6.0
        result = module.evaluate(
            rows, self.spec, self.games, range_from_values,
            {"qwen/qwen-2.5-7b-instruct": 7.6}, 2.57,
            order_sensitivity=[],
        )
        summary = result["summaries"][0]
        self.assertEqual(summary["mean_deficit_pp_valid"], 0.0)
        self.assertEqual(summary["mean_deficit_pp_strict"], 2.0)
        self.assertFalse(summary["below_primary_critical_value"])
        self.assertEqual(
            result["threshold_sensitivity_basis"],
            "strict_invalid_policy_before_adjustment_usual_order",
        )

    def test_repository_baseline_and_model_sizes_are_loaded(self):
        self.assertAlmostEqual(module.always_try_baseline(), 2.57, places=2)
        sizes = module.load_model_sizes()
        self.assertAlmostEqual(sizes["google/gemma-3-4b-it"], 4.300079472)
        self.assertEqual(
            sizes["qwen/qwen3.5-9b#reasoning-off"],
            sizes["qwen/qwen3.5-9b"],
        )

    def test_result_sources_are_repository_relative_and_use_overrides(self):
        result = module.evaluate(
            self.rows(), self.spec, self.games, self.range_fn,
            {"qwen/qwen-2.5-7b-instruct": 7.6}, 2.57,
            order_sensitivity=[],
            key_source=ROOT / "tests" / "fixtures" / "key.json",
            model_facts_source=ROOT / "tests" / "fixtures" / "models.json",
            order_report_source=ROOT / "tests" / "fixtures" / "order.md",
        )
        self.assertEqual(result["fixed_baseline"]["source"], "tests/fixtures/key.json")
        self.assertEqual(result["model_size_source"], "tests/fixtures/models.json")
        self.assertEqual(
            result["action_order_sensitivity"]["source"],
            "tests/fixtures/order.md",
        )
        self.assertNotIn("C:\\", json.dumps(result))

    def test_source_outside_repository_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "outside the repository"):
                module.repository_path(Path(directory) / "key.json")

    def test_balanced_order_results_use_upper_range_for_primary_gate(self):
        rows = module.load_order_sensitivity()
        ministral_c = next(
            row
            for row in rows
            if row["model_id"] == "mistralai/ministral-8b-2512"
            and row["condition"] == "components"
        )
        self.assertEqual(ministral_c["plays"], 200)
        self.assertAlmostEqual(ministral_c["mean_deficit_pp"], 0.88)
        self.assertAlmostEqual(ministral_c["deficit_95_hi_pp"], 1.19)

        result = module.evaluate(
            self.rows(), self.spec, self.games, self.range_fn,
            {"qwen/qwen-2.5-7b-instruct": 7.6}, 2.57,
            order_sensitivity=[ministral_c],
        )
        balanced = result["action_order_sensitivity"]["rows"][0]
        self.assertFalse(balanced["below_primary_critical_value"])
        self.assertIsNone(balanced["usual_order_below_primary_critical_value"])

    def test_retired_models_are_excluded_from_every_evaluation_table(self):
        retired = next(iter(module.run_trial.RETIRED))
        retired_rows = [dict(row, model_id=retired) for row in self.rows()]
        result = module.evaluate(
            self.rows() + retired_rows,
            self.spec,
            self.games,
            self.range_fn,
            {"qwen/qwen-2.5-7b-instruct": 7.6, retired: 1.2},
            2.57,
            order_sensitivity=[
                {
                    "model_id": retired,
                    "condition": "none",
                    "mean_deficit_pp": 0.0,
                    "deficit_95_lo_pp": 0.0,
                    "deficit_95_hi_pp": 0.0,
                    "plays": 200,
                }
            ],
        )
        self.assertNotIn(retired, {row["model_id"] for row in result["summaries"]})
        self.assertNotIn(
            retired,
            {
                row["model_id"]
                for row in result["action_order_sensitivity"]["rows"]
            },
        )


if __name__ == "__main__":
    unittest.main()
