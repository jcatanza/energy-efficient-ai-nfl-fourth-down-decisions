"""
Offline tests for the reason-first rerun: cases/make_reason_first.py, reason_first/compare.py and
the --tag reports of judge/score_judge.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
for sub in ("cases", "reason_first", "judge"):
    sys.path.insert(0, str(STUDY / sub))

import compare  # noqa: E402
import make_reason_first as mrf  # noqa: E402
import score_judge as sj  # noqa: E402

FORM = '{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}'


class ReasonFirstPromptTests(unittest.TestCase):
    def test_swaps_the_two_fields_and_nothing_else(self):
        p = "Head.\n\nReply with JSON only, in this form:\n" + FORM + "\n"
        out = mrf.reason_first(p)
        self.assertEqual(
            out,
            "Head.\n\nReply with JSON only, in this form:\n"
            '{"rationale": "at most three sentences", "recommended_action": '
            '"try_for_first_down" | "field_goal" | "punt"}\n',
        )

    def test_two_action_form(self):
        p = '{"recommended_action": "try_for_first_down" | "field_goal", "rationale": "at most three sentences"}'
        self.assertTrue(mrf.reason_first(p).startswith('{"rationale"'))

    def test_stops_without_exactly_one_form(self):
        with self.assertRaises(ValueError):
            mrf.reason_first("no form here")
        with self.assertRaises(ValueError):
            mrf.reason_first(FORM + FORM)

    def test_build_keeps_cases_and_marks_provenance(self):
        src = {
            "provenance": {"x": 1},
            "cases": [
                {"case_id": "c01", "actions": ["punt"], "prompts": {"none": FORM}}
            ],
        }
        path = Path(tempfile.mkdtemp()) / "cases.json"
        path.write_text(json.dumps(src), encoding="utf-8")
        out = mrf.build(path)
        self.assertEqual(out["cases"][0]["case_id"], "c01")
        self.assertTrue(out["cases"][0]["prompts"]["none"].startswith('{"rationale"'))
        self.assertEqual(out["provenance"]["x"], 1)
        self.assertIn("reason_first", out["provenance"])


def rec(
    model="m/a", case="c01", cond="none", seed=1, action="punt", raw=None, outcome="ok"
):
    return {
        "model_id": model, "case_id": case, "condition": cond, "seed": seed,
        "outcome": outcome, "recommended_action": action, "rationale": "Punt.",
        "raw_output": raw if raw is not None else '{"rationale": "Punt.", "recommended_action": "punt"}',
    }  # fmt: skip


def write_jsonl(records):
    path = Path(tempfile.mkdtemp()) / "t.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    return path


class CompareTests(unittest.TestCase):
    def test_reason_first_share_reads_the_raw_order(self):
        path = write_jsonl(
            [
                rec(seed=1),
                rec(seed=2, raw='{"recommended_action": "punt", "rationale": "Punt."}'),
                rec(seed=3, outcome="not_json"),
            ]
        )
        self.assertEqual(compare.reason_first_share(path), (1, 2))

    def test_seed_change_counts_differing_seed_pairs(self):
        path = write_jsonl(
            [
                rec(seed=1),
                rec(seed=2),
                rec(seed=3, action="field_goal"),
                rec(model="m/b"),
            ]
        )
        self.assertEqual(compare.seed_change(path, "m/a"), (3, 2))
        self.assertEqual(compare.seed_change(path, None), (3, 2))

    def test_mean_range(self):
        m, lo, hi = compare.mean_range([1.0, 3.0])
        self.assertEqual(m, 2.0)
        self.assertAlmostEqual(hi - m, 1.96 * 2**0.5 / 2**0.5, places=6)
        self.assertIsNone(compare.mean_range([]))
        self.assertEqual(compare.mean_range([5.0]), (5.0, 5.0, 5.0))

    def test_by_model_pairs_only_shared_keys(self):
        main = {
            ("m/a", "c01", "none", 1): ("punt", 1.0),
            ("m/a", "c02", "none", 1): ("punt", 2.0),
        }
        rf = {
            ("m/a", "c01", "none", 1): ("field_goal", 0.0),
            ("m/b", "c01", "none", 1): ("punt", 0),
        }
        keys, changed, a, b = compare.by_model(main, rf, "m/a")
        self.assertEqual((len(keys), changed, a, b), (1, 1, [1.0], [0.0]))

    def test_report_has_the_baseline_column(self):
        main = {("m/a", "c01", "none", 1): ("punt", 1.0)}
        rf = {("m/a", "c01", "none", 1): ("punt", 0.5)}
        with mock.patch.object(compare, "MODEL_NAMES", {"m/a": "Model A"}):
            text = compare.report(main, rf, (1, 1), lambda m: (4, 1))
        self.assertIn("| Model A | 1 | 0 (0%) | 25% | 1.00 | 0.50 | -0.50 |", text)
        self.assertIn("1 of 1 valid reason-first replies", text)


class OtherTrialReportTests(unittest.TestCase):
    def test_replaces_the_label_check_and_self_agreement_sections(self):
        fake = (
            "# Title\n\n## Check against the hand labels\n\nsheet text\n\n"
            "## The judge against itself\n\nRuns agree on 0 of 0.\n\n## Results\n\nrows\n"
        )
        with mock.patch.object(sj, "report", lambda rows, check, check2=None: fake):
            text = sj.other_trial_report([])
        self.assertNotIn("sheet text", text)
        self.assertNotIn("0 of 0", text)
        self.assertIn("checked in `judge_scores.md`", text)
        self.assertIn("judged once (run 1)", text)
        self.assertIn("## Results\n\nrows", text)


if __name__ == "__main__":
    unittest.main()
