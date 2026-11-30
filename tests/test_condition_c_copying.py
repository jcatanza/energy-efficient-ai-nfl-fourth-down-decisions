"""
Offline tests for checkpoint7/nfl-fourth-down/equal_weights/condition_c_copying.py: how often the
small models take the action with the most expected points (study log entry 75).

They check the count on small made-up rows, and that the committed page holds the shares the
script computes.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
PAGE = STUDY / "results" / "condition_c_copying.md"
sys.path.insert(0, str(STUDY / "equal_weights"))
sys.path.insert(0, str(STUDY / "real_mix"))

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

if HAVE_NUMPY:
    import condition_c_copying as cc


def row(case, chosen, outcome="ok", model="m", cond="risk_no_labels"):
    return dict(model_id=model, condition=cond, case_id=case, outcome=outcome, chosen=chosen)


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed by the scorer modules")
class TestTopShare(unittest.TestCase):
    TOP = {"two": "go", "three": "fg"}
    N_ACTIONS = {"two": 2, "three": 3}

    def test_counts_valid_replies_in_designed_orders_only(self):
        self.assertEqual(tuple(cc.srm.sb.orders_of(2)), ("usual", "reversed"))
        self.assertEqual(tuple(cc.srm.sb.orders_of(3)), ("usual", "rotation 2", "rotation 3"))
        orders = {
            "usual": [row("two", "go"), row("two", "punt"), row("two", None, "empty"),
                      row("two", "go", model="other"), row("two", "go", cond="components"),
                      row("three", "fg")],
            # The reversed three-action reply enters no figure, so it is not counted.
            "reversed": [row("two", "go"), row("three", "fg")],
            "rotation 2": [row("three", "punt")],
        }
        # Counted: usual go, punt and fg; reversed go; rotation 2 punt. Three take the top action.
        self.assertEqual(
            cc.top_share(orders, self.TOP, self.N_ACTIONS, "m", "risk_no_labels"), (3, 5)
        )

    def test_a_play_without_expected_points_stops_the_check(self):
        with self.assertRaises(ValueError):
            cc.top_share({"usual": [row("four", "go")]}, self.TOP, self.N_ACTIONS,
                         "m", "risk_no_labels")

    def test_no_valid_reply_stops_the_check(self):
        with self.assertRaises(ValueError):
            cc.top_share({"usual": [row("two", None, "empty")]}, self.TOP, self.N_ACTIONS,
                         "m", "risk_no_labels")


class TestPage(unittest.TestCase):
    def test_shares_and_summary(self):
        text = PAGE.read_text(encoding="utf-8")
        for line in (
            "| Gemma 4 26B A4B | 86.5% | 97.9% | 2,255 | 0.15 |",
            "| Nemotron 3 Nano 30B A3B | 65.8% | 99.9% | 2,253 | 0.30 |",
            "| Qwen3.5-9B, reasoning off (control) | 78.4% | 90.1% | 2,248 | 0.40 |",
        ):
            self.assertIn(line, text)
        self.assertIn("gives up 0.30 points of win probability per play", text)
        self.assertIn(
            "4 of the 10 small models take the top expected-points action in 99% or more", text
        )
        self.assertEqual(text.count("\n| "), 11)  # the header and ten model rows


if __name__ == "__main__":
    unittest.main()
