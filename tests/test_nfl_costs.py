"""
Offline tests for checkpoint7/nfl-fourth-down/costs/cost_time.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "costs"))
sys.path.insert(0, str(STUDY))

import cost_time as ct  # noqa: E402

PRICE = {"host": "h", "input": 4.0, "output": 20.0}


class CostTimeTests(unittest.TestCase):
    def test_call_cost_from_tokens(self):
        r = {"input_tokens": 250, "output_tokens": 500}
        self.assertAlmostEqual(ct.call_cost(r, PRICE), 0.011)

    def test_a_call_with_no_tokens_costs_nothing(self):
        self.assertEqual(ct.call_cost({"input_tokens": None}, PRICE), 0.0)

    def test_percentile_nearest_rank(self):
        xs = list(range(1, 11))
        self.assertEqual(ct.percentile(xs, 50), 5)
        self.assertEqual(ct.percentile(xs, 90), 9)

    def test_every_run_model_has_a_price(self):
        prices = ct.load_prices()
        import run_trial as rt

        self.assertEqual(set(prices), {m for m, _ in rt.MODELS + rt.LARGE_MODELS})

    def test_summary_keeps_the_billed_total(self):
        recs = [
            {
                "input_tokens": 100,
                "output_tokens": 100,
                "elapsed_s": 1.0,
                "cost_usd": 0.0024,
            },
            {
                "input_tokens": 100,
                "output_tokens": 100,
                "elapsed_s": 3.0,
                "cost_usd": 0.0024,
            },
        ]
        s = ct.summary(recs, PRICE)
        self.assertAlmostEqual(s["cost_total"], s["billed_total"])
        self.assertEqual(s["median_s"], 1.0)


if __name__ == "__main__":
    unittest.main()
