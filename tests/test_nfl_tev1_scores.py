"""
Tests for colab/score_tev1.py, which scores Tev1 4B, Tev1 0.8B and their Qwen3.5 base models on
the 2026 plays (study log entry 42). The unit tests use hand-made records; the last class reads
the committed run files in results/colab_tev1/.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "colab"))

import score_tev1 as t1  # noqa: E402

TRY, FG, PUNT = "try_for_first_down", "field_goal", "punt"


def record(case, chosen, model=t1.TEV1_4B, cond="none", outcome="ok"):
    return {
        "model_id": model,
        "case_id": case,
        "condition": cond,
        "outcome": outcome,
        "recommended_action": chosen,
    }


class ChoiceCountTest(unittest.TestCase):
    def test_counts_cover_the_test_plays_and_valid_choices_only(self):
        recs = [
            record("c01", TRY),
            record("c02", PUNT),
            record("b01", FG),  # a between play
            record("c03", FG, outcome="call_error"),
            record("c01", FG, model=t1.QWEN_4B),
        ]
        counts = t1.choice_counts(recs)
        self.assertEqual(counts[(t1.TEV1_4B, "none")], {TRY: 1, FG: 0, PUNT: 1})
        self.assertEqual(counts[(t1.QWEN_4B, "none")], {TRY: 0, FG: 1, PUNT: 0})


class TopLetterTest(unittest.TestCase):
    def check(self, counts):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "top_not_letter.json").write_text(json.dumps(counts))
            return t1.check_top_letters(Path(d))

    def test_a_prompt_whose_top_token_is_not_a_letter_stops_the_script(self):
        counts = dict.fromkeys(t1.tv.MODELS, 0)
        self.assertEqual(self.check(counts), counts)
        with self.assertRaises(ValueError):
            self.check({**counts, "tev1_4b": 1})
        with self.assertRaises(ValueError):
            self.check({"tev1_4b": 0})


class CommittedRunTest(unittest.TestCase):
    def test_every_prompt_is_in_the_run_and_names_its_most_probable_action(self):
        by_file = t1.load_records()
        every = [r for recs in by_file.values() for r in recs]
        self.assertEqual(len(every), 9024)
        self.assertEqual({r["outcome"] for r in every}, {"ok"})
        self.assertEqual({r["model_id"] for r in every}, set(t1.NAMES))
        ties, first = t1.sn.check_choices(every)
        self.assertEqual(ties, first)

    def test_the_rebuilt_run_figures_equal_run_info(self):
        info, rebuilt = t1.rebuild()  # raises if a checked figure differs
        self.assertEqual(set(rebuilt), set(t1.NAMES))
        self.assertEqual(sum(r["calls"] for r in rebuilt.values()), 9024)

    def test_the_committed_report_is_what_the_scorer_writes(self):
        self.assertEqual(t1.build_report(), t1.OUT_MD.read_text(encoding="utf-8"))

    def test_both_tev1_models_always_try_with_only_the_game_situation(self):
        text = t1.OUT_MD.read_text(encoding="utf-8")
        self.assertIn(
            "Tev1 4B and Tev1 0.8B try for a first down on all 200 plays", text
        )


if __name__ == "__main__":
    unittest.main()
