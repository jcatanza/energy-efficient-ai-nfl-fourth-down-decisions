"""
Offline tests for scores_200/latency_200.py and judge/weaker_judge_sheet.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
for sub in ("scores_200", "judge", ""):
    sys.path.insert(0, str(STUDY / sub))

import judge_reasons as jr  # noqa: E402
import latency_200 as lat  # noqa: E402
import weaker_judge_sheet as ws  # noqa: E402


class TestLatency(unittest.TestCase):
    def test_only_first_attempt_calls_count(self):
        self.assertTrue(lat.first_try({"attempts": 1, "call_error": None}))
        self.assertFalse(lat.first_try({"attempts": 2, "call_error": None}))
        self.assertFalse(lat.first_try({"attempts": 1, "call_error": "HTTP 429"}))

    def test_p90_is_inclusive(self):
        self.assertEqual(lat.p90(list(range(1, 12))), 10.0)
        self.assertEqual(lat.p90([3.0]), 3.0)
        self.assertIsNone(lat.p90([]))


def reply(case, seed=1):
    return {"model_id": "m", "case_id": case, "condition": "none", "seed": seed}


def row(r, result):
    return {**r, "result": result}


class TestSheet3(unittest.TestCase):
    def test_takes_only_weak_flags_and_fills_with_double_passes(self):
        reps = [reply(f"c{i:02d}") for i in range(1, 9)]
        large = ["argues for choice"] * 8
        large[1] = "argues for another"  # both judges flag c02: not "only the smaller"
        weak = ["argues for choice"] * 8
        weak[0] = "unclear"  # only the smaller judge flags c01
        weak[1] = "argues for another"
        weak[2] = (
            "argues for another"  # c03 is flagged only by the smaller, but already labeled
        )
        rows_large = [row(r, x) for r, x in zip(reps, large)]
        rows_weak = [row(r, x) for r, x in zip(reps, weak)]
        labeled = {jr.reply_key(reps[2])}
        sample, n_only = ws.draw_sample_3(reps, rows_large, rows_weak, labeled, n=4)
        cases = {r["case_id"] for r in sample}
        self.assertEqual(n_only, 1)
        self.assertEqual(len(sample), 4)
        self.assertIn("c01", cases)
        self.assertNotIn("c02", cases)
        self.assertNotIn("c03", cases)
        self.assertEqual(
            sample, ws.draw_sample_3(reps, rows_large, rows_weak, labeled, n=4)[0]
        )

    def test_disagreements_name_the_flagging_judge_and_the_side_the_label_takes(self):
        reps = [reply(f"c{i:02d}") for i in range(1, 8)]
        ok, other, failed = "argues for choice", "argues for another", "judge failed"
        large = [ok, ok, other, other, ok, ok, other]
        weak = [ok, "unclear", ok, ok, other, failed, other]
        rows_large = [
            {**row(r, x), "chosen": "field_goal", "run1": None}
            for r, x in zip(reps, large)
        ]
        rows_weak = [
            {**row(r, x), "chosen": "field_goal", "run1": None}
            for r, x in zip(reps, weak)
        ]
        hand = {
            jr.reply_key(reps[1]): ("N01", "unclear"),  # says no, as the smaller judge
            jr.reply_key(reps[2]): (
                "M01",
                "field_goal",
            ),  # says yes, as the smaller judge
            jr.reply_key(reps[3]): ("M02", "punt"),  # says no, as the larger judge
        }
        dis, n_failed = ws.disagreements(rows_large, rows_weak, hand)
        got = {d["label_id"]: (d["flagged_by"], d["sides_with"]) for d in dis}
        self.assertEqual(n_failed, 1)  # c06: the smaller judge failed
        self.assertEqual(len(dis), 4)  # c01 and c07: the judges agree
        self.assertEqual(got["N01"], (ws.WEAK, ws.WEAK))
        self.assertEqual(got["M01"], (ws.LARGE, ws.WEAK))
        self.assertEqual(got["M02"], (ws.LARGE, ws.LARGE))
        self.assertEqual(got[None], (ws.WEAK, None))  # c05 has no hand label

    def test_retired_models_are_left_out_by_the_runners_own_list(self):
        self.assertIs(ws.RETIRED, jr.rt.RETIRED)
        self.assertIn("meta-llama/llama-3.2-1b-instruct", ws.RETIRED)
        self.assertFalse(ws.in_study({"model_id": "meta-llama/llama-3.2-1b-instruct"}))
        self.assertTrue(ws.in_study({"model_id": "mistralai/ministral-8b-2512"}))


if __name__ == "__main__":
    unittest.main()
