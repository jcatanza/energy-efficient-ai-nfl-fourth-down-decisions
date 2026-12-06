"""
Offline tests for checkpoint7/nfl-fourth-down/reasons/repeated_449.py: the count of reasons
repeated on different plays, all 449 plays. No model call is made and no reply file is read.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "reasons"))

try:
    import repeated_449 as r449
except ImportError:  # the scorers need numpy and the study's other packages
    r449 = None


def row(model, cond, case, text, outcome="ok"):
    return {
        "model_id": model,
        "condition": cond,
        "case_id": case,
        "rationale": text,
        "outcome": outcome,
    }


@unittest.skipIf(r449 is None, "the scorers' packages are not installed")
class Repeated449Tests(unittest.TestCase):
    def test_usual_replies_keep_valid_rows_of_each_models_own_conditions(self):
        small, large = r449.ew.small_models()[0], r449.ew.LARGE_MODELS[0]
        small_cond = r449.ew.SMALL_CONDITIONS[0][0]
        large_cond = r449.ew.LARGE_BASELINES[0][0]
        small_only = next(
            c
            for c, _ in r449.ew.SMALL_CONDITIONS
            if c not in dict(r449.ew.LARGE_BASELINES)
        )
        sources = {
            c: {"usual": [], "reversed": []}
            for c, _ in r449.ew.SMALL_CONDITIONS + r449.ew.LARGE_BASELINES
        }
        sources[small_cond]["usual"] += [
            row(small, small_cond, "c1", "Go."),
            row(small, small_cond, "c2", "", outcome="invalid"),  # not a valid reply
        ]
        sources[small_cond]["reversed"].append(
            row(small, small_cond, "c4", "Punt.")
        )  # not the usual order
        sources[large_cond]["usual"].append(row(large, large_cond, "c5", "Go."))
        sources[small_only]["usual"].append(
            row(large, small_only, "c6", "Go.")
        )  # a large model never answers it
        got = r449.usual_replies(sources)
        self.assertEqual(
            set(got), set(r449.ew.small_models()) | set(r449.ew.LARGE_MODELS)
        )
        self.assertNotIn("c2", [r["case_id"] for r in got[small]])
        self.assertNotIn("c4", [r["case_id"] for r in got[small]])
        self.assertIn("c1", [r["case_id"] for r in got[small]])
        self.assertIn("c5", [r["case_id"] for r in got[large]])
        self.assertNotIn("c6", [r["case_id"] for r in got[large]])

    def test_page_gives_counts_and_shares_per_model(self):
        model = r449.ew.small_models()[0]
        rows = [
            row(model, "none", "c1", "Kick it."),
            row(model, "none", "c2", "kick it."),
            row(model, "none", "c3", "Trail by 7."),
            row(model, "none", "c4", "Trail by 3."),
        ]
        text = r449.page({model: rows})
        line = next(
            x
            for x in text.splitlines()
            if x.startswith(f"| {r449.ew.sc.NAMES[model]} |")
        )
        self.assertEqual(
            line, f"| {r449.ew.sc.NAMES[model]} | 4 | 2 (50.0%) | 4 (100.0%) |"
        )

    def test_keep_rationale_carries_each_reason_into_its_scored_row(self):
        def fake(records, key):
            return [{"case_id": r["case_id"]} for r in records]

        with mock.patch.object(r449.st, "score_calls", fake):
            original = r449.keep_rationale()
            self.assertIs(original, fake)
            got = r449.st.score_calls(
                [{"case_id": "c1", "rationale": "Go."}, {"case_id": "c2"}], None
            )
        self.assertEqual(
            got,
            [{"case_id": "c1", "rationale": "Go."}, {"case_id": "c2", "rationale": ""}],
        )

    def test_committed_page_lists_the_twelve_models(self):
        text = r449.OUT_MD.read_text(encoding="utf-8")
        rows = [
            x
            for x in text.splitlines()
            if x.startswith("| ") and not x.startswith("| Model")
        ]
        self.assertEqual(len(rows), 12)
        for model in r449.ew.small_models() + list(r449.ew.LARGE_MODELS):
            self.assertIn(f"| {r449.ew.sc.NAMES[model]} |", text)


if __name__ == "__main__":
    unittest.main()
