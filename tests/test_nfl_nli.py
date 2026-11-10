"""
Offline tests for checkpoint7/nfl-fourth-down/nli/. No model is loaded.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NLI_DIR = ROOT / "checkpoint7" / "nfl-fourth-down" / "nli"
sys.path.insert(0, str(NLI_DIR))

import nli_check as nc  # noqa: E402
import score_nli as sn  # noqa: E402


def reply(case="c01", seed=1, reason="Kick it."):
    return {"model_id": "m/a", "case_id": case, "condition": "none", "seed": seed,
            "rationale": reason, "recommended_action": "field_goal", "outcome": "ok"}  # fmt: skip


class VerdictTests(unittest.TestCase):
    def test_highest_entailment_wins(self):
        self.assertEqual(nc.verdict({"punt": 0.7, "field_goal": 0.6}), "punt")

    def test_unclear_when_none_exceeds_the_threshold(self):
        self.assertEqual(nc.verdict({"punt": 0.5, "field_goal": 0.2}), "unclear")

    def test_run_scores_one_hypothesis_per_offered_action(self):
        seen = []

        def scorer(pairs):
            seen.extend(pairs)
            return [0.9 if "field goal" in h else 0.1 for _, h in pairs]

        recs = nc.run([reply()], {"c01": ["try_for_first_down", "field_goal"]}, scorer)
        self.assertEqual(len(seen), 2)
        self.assertEqual(recs[0]["verdict"], "field_goal")
        self.assertEqual(
            recs[0]["entail"], {"try_for_first_down": 0.1, "field_goal": 0.9}
        )


class ScoreTests(unittest.TestCase):
    def test_load_nli_keys_by_reply(self):
        path = Path(tempfile.mkdtemp()) / "n.jsonl"
        rec = {"model_id": "m/a", "case_id": "c01", "condition": "none", "seed": 1,
               "verdict": "punt", "entail": {}, "revision": "r"}  # fmt: skip
        path.write_text(json.dumps(rec) + "\n", encoding="utf-8")
        self.assertEqual(
            sn.load_nli(path)[("m/a", "c01", "none", 1)]["verdict"], "punt"
        )

    def test_agreement_on_the_yes_no_question(self):
        rows = [
            {"hand": "punt", "chosen": "punt", "nli": "punt", "judge": "punt"},
            {"hand": "unclear", "chosen": "punt", "nli": "field_goal", "judge": "punt"},
            {"hand": "punt", "chosen": "punt", "nli": "unclear", "judge": "punt"},
        ]
        # row 2: hand says no, NLI says no -> agree; row 3: hand yes, NLI no -> disagree
        self.assertEqual(sn.agreement(rows, "nli"), 2)
        self.assertEqual(sn.agreement(rows, "judge"), 2)
        self.assertEqual(sn.agreement(rows, "try_for_first_down"), 1)


if __name__ == "__main__":
    unittest.main()
