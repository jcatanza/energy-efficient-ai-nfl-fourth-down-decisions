"""
Offline tests for the data behind checkpoint7/nfl-fourth-down/figures/make_figures.py.
Nothing is drawn, so matplotlib is not needed.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "figures"))

import make_figures as mf  # noqa: E402


class FigureDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.key = mf.load_rows()

    def test_always_try_matches_the_report(self):
        self.assertAlmostEqual(mf.always_try(self.key), 2.17, places=2)
        self.assertAlmostEqual(mf.always_try(self.key, "close"), 0.45, places=2)

    def test_ranges_cover_every_model_and_condition_run(self):
        rng = mf.ranges(self.rows, self.key)
        self.assertEqual(len(rng), 7 * 3 + 2 * 2)
        self.assertAlmostEqual(
            rng[("qwen/qwen-2.5-7b-instruct", "components")]["given"], 0.95, places=2
        )

    def test_cost_per_1000_for_every_model(self):
        cost = mf.cost_per_1000()
        self.assertEqual(set(cost), set(mf.NAMES))
        self.assertAlmostEqual(cost["anthropic/claude-opus-5.5"], 7.46, places=2)


if __name__ == "__main__":
    unittest.main()
