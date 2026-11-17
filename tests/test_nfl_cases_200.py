"""
Offline tests for the 200-play case set, checkpoint7/nfl-fourth-down/cases_200/.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "cases"))

import build_cases as bc  # noqa: E402


def load(folder, name):
    return json.loads((STUDY / folder / name).read_text(encoding="utf-8"))["cases"]


B_TO_D = ("none", "components", "full")  # the conditions of systems B, C and D


class Cases200Tests(unittest.TestCase):
    def test_strata_take_200_and_contain_the_50(self):
        self.assertEqual(sum(s[3] for s in bc.STRATA_200), 200)
        small = {s[0]: s[3] for s in bc.STRATA}
        for label, _, _, k in bc.STRATA_200:
            self.assertGreaterEqual(k, small[label])

    def test_first_50_are_the_study_cases_unchanged(self):
        old = {c["case_id"]: c for c in load("cases", "cases.json")}
        new = {c["case_id"]: c for c in load("cases_200", "cases.json")}
        self.assertEqual(len(new), 200)
        for cid, c in old.items():
            # Systems B to D only: system G's prompt (16 November 2026) and the heuristics
            # trials' prompts (17 November) come from their own builders.
            b_to_d = {k: p for k, p in new[cid]["prompts"].items() if k in B_TO_D}
            self.assertEqual(b_to_d, c["prompts"])

    def test_keys_agree_on_the_first_50_and_split_evenly(self):
        old = {k["case_id"]: k for k in load("cases", "key.json")}
        new = load("cases_200", "key.json")
        for k in new:
            if k["case_id"] in old:
                self.assertEqual(k["best_action"], old[k["case_id"]]["best_action"])
        self.assertEqual(Counter(k["kind"] for k in new), {"close": 100, "clear": 100})
        self.assertEqual(len({(k["game_id"], k["play_id"]) for k in new}), 200)


if __name__ == "__main__":
    unittest.main()
