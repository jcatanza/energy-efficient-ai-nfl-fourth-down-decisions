"""
Offline tests for checkpoint7/nfl-fourth-down/equal_weights/invalid_as_worst_check.py: invalid
replies scored as the worst action, or as a random action, under the paper's design (study log
entry 74).

They check the rescoring on small made-up rows, and that the committed page holds the counts and
verdicts the script computes.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
PAGE = STUDY / "results" / "invalid_as_worst_equal_weights.md"
sys.path.insert(0, str(STUDY / "equal_weights"))
sys.path.insert(0, str(STUDY / "real_mix"))

try:
    import numpy  # noqa: F401
    import pandas  # noqa: F401

    HAVE_PACKAGES = True
except ImportError:
    HAVE_PACKAGES = False

if HAVE_PACKAGES:
    import invalid_as_worst as iaw
    import invalid_as_worst_check as iwc


def row(case, outcome, deficit=None, worst=4.0, chosen="punt"):
    return dict(
        model_id="m",
        condition="none",
        case_id=case,
        outcome=outcome,
        chosen=chosen if outcome == "ok" else None,
        deficit_pp=deficit,
        worst_pp=worst,
        match=outcome == "ok" and deficit == 0,
    )


@unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
class TestRescoring(unittest.TestCase):
    # A play whose actions give up 0, 1.8 and 4.0: the worst is 4.0 and the mean 1.9333...
    KEY = {"c1": {"deficit": {"go": 0.0, "fg": 1.8, "punt": 4.0}}}

    def test_worst_matches_the_table_4_check(self):
        rows = [row("c1", "ok", 1.8), row("c1", "empty"), row("c1", "not_json")]
        self.assertEqual(iwc.rescore(rows, lambda r: r["worst_pp"]), iaw.as_worst(rows))

    def test_random_scores_the_mean_of_the_offered_actions(self):
        sources = {"none": {"usual": [row("c1", "ok", 1.8), row("c1", "empty")]}}
        out = iwc.rescored_sources(sources, self.KEY, "random")
        scored = out["none"]["usual"]
        self.assertEqual(scored[0], sources["none"]["usual"][0])  # a valid reply is unchanged
        self.assertEqual(scored[1]["outcome"], "ok")
        self.assertAlmostEqual(scored[1]["deficit_pp"], (0.0 + 1.8 + 4.0) / 3)

    def test_shared_orders_stay_shared(self):
        orders = {"usual": [row("c1", "empty")]}
        out = iwc.rescored_sources({"none": orders, "components": orders}, self.KEY, "worst")
        self.assertIs(out["none"], out["components"])
        self.assertEqual(out["none"]["usual"][0]["deficit_pp"], 4.0)

    def test_a_call_error_stops_the_check(self):
        with self.assertRaises(ValueError):
            iwc.rescore([row("c1", "call_error")], lambda r: r["worst_pp"])


class TestPage(unittest.TestCase):
    def test_counts_and_verdicts(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn("lie 116,400 replies; 577 of them are invalid (0.50%)", text)
        self.assertIn("344 empty, 233 malformed (not JSON)", text)
        for line in (
            "| Reliability test | 54 | 26 | 25 | 1 | 25 | 1 |",
            "| H1 (non-inferiority against each large model) | 20 | 2 | 2 | 0 | 2 | 0 |",
            "| H2 (Lu's 40 comparisons against Condition A) | 40 | 30 | 31 | 1 | 30 | 0 |",
        ):
            self.assertIn(line, text)
        self.assertIn("differ from Lu's published ones by at most 3.2e-13", text)
        # The one reliability verdict that changes, under both scores.
        self.assertIn(
            "| Qwen3.5-9B, reasoning on | Condition B | 2,204 of 2,256 (97.7%) | 300 / 300 "
            "| 0.76 (0.62 to 0.91) | 0.88 (0.74 to 1.04) | 0.80 (0.67 to 0.95) | yes / no / no |",
            text,
        )


if __name__ == "__main__":
    unittest.main()
