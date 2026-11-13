"""
Tests for colab/score_nimble.py, which scores Nimble and its base model on the 2026 plays
(study log entry 37). The unit tests use hand-made records; the last class reads the committed
run files in results/colab_nimble/.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "colab"))

import score_nimble as sn  # noqa: E402

TRY, FG, PUNT = "try_for_first_down", "field_goal", "punt"


def record(chosen, probs, actions=None, model=sn.NIMBLE):
    return {
        "model_id": model,
        "case_id": "c01",
        "condition": "none",
        "outcome": "ok",
        "recommended_action": chosen,
        "probabilities": probs,
        "actions": actions or list(probs),
    }


class ChoiceTest(unittest.TestCase):
    def test_a_choice_that_is_not_the_most_probable_stops_the_script(self):
        with self.assertRaises(ValueError):
            sn.check_choices([record(TRY, {TRY: 0.4, FG: 0.6})])

    def test_ties_are_counted_with_the_first_listed_action(self):
        recs = [
            record(TRY, {TRY: 0.7, FG: 0.3}),
            record(FG, {FG: 0.5, TRY: 0.5}, actions=[FG, TRY]),
            record(TRY, {FG: 0.5, TRY: 0.5}, actions=[FG, TRY]),
        ]
        self.assertEqual(sn.check_choices(recs), (2, 1))


class OrderAgreementTest(unittest.TestCase):
    def test_a_play_counts_only_when_every_order_it_needs_agrees(self):
        def row(case, order_choice, model=sn.NIMBLE, cond="none"):
            return {
                "model_id": model,
                "case_id": case,
                "condition": cond,
                "chosen": order_choice,
            }

        by_order = {
            "usual": [row("c01", TRY), row("c02", TRY)],
            "reversed": [row("c01", TRY)],
            "rotation 2": [row("c02", PUNT)],
            "rotation 3": [row("c02", TRY)],
        }
        agree = sn.order_agreement(by_order, {"c01": 2, "c02": 3})
        self.assertEqual(agree[(sn.NIMBLE, "none")], (1, 2))


class CommittedRunTest(unittest.TestCase):
    def test_every_prompt_is_in_the_run_and_names_its_most_probable_action(self):
        by_file = sn.load_records()
        every = [r for recs in by_file.values() for r in recs]
        self.assertEqual(len(every), 4512)
        self.assertEqual({r["outcome"] for r in every}, {"ok"})
        ties, first = sn.check_choices(every)
        self.assertEqual(ties, first)

    def test_the_rebuilt_run_figures_equal_run_info(self):
        info, rebuilt = sn.rebuild()  # raises if a checked figure differs
        self.assertEqual(set(rebuilt), {sn.NIMBLE, sn.BASE})
        self.assertEqual(sum(r["calls"] for r in rebuilt.values()), 4512)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "needs numpy")
    def test_the_committed_report_is_what_the_scorer_writes(self):
        self.assertEqual(sn.build_report(), sn.OUT_MD.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
