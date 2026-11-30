"""The 149 extra plays (study log entry 78): checks on the committed files, with no data folder."""

import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "cases"))

import build_cases  # noqa: E402

FILES = (
    "cases.json",
    "cases_reordered.json",
    "cases_rotation2.json",
    "cases_rotation3.json",
)
# The study's Conditions A to E, by the names the case files use.
CONDITIONS = ("none", "components", "risk_no_labels", "heuristics_b", "heuristics_c")


def load(folder, name):
    return json.loads((STUDY / folder / name).read_text(encoding="utf-8"))["cases"]


def play(k):
    return (k["game_id"], int(k["play_id"]))


def shape(prompt):
    """The first 18 characters of each of a prompt's lines, with every number written as #."""
    text = re.sub(r"\d+(\.\d+)?", "#", prompt)
    return tuple(
        sorted(set(re.sub(r"[-+]#", "#", line)[:18] for line in text.split("\n")))
    )


class ExtraPlaysTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = load("cases_extra", "key.json")
        cls.earlier = load("cases_200", "key.json") + load("cases_between", "key.json")
        cls.files = {name: load("cases_extra", name) for name in FILES}

    def test_the_study_has_150_close_150_between_and_149_clear_plays(self):
        kinds = Counter(k["kind"] for k in self.key + self.earlier)
        self.assertEqual(kinds, {"close": 150, "between": 150, "clear": 149})

    def test_the_group_totals_match_the_builder(self):
        groups = Counter(
            f"{k['kind']}_{len(k['win_probability'])}" for k in self.key + self.earlier
        )
        self.assertEqual(groups, {s[0]: s[3] for s in build_cases.STRATA_ALL})

    def test_no_extra_play_or_id_repeats_an_earlier_one(self):
        self.assertEqual(len({play(k) for k in self.key}), 149)
        self.assertFalse({play(k) for k in self.key} & {play(k) for k in self.earlier})
        self.assertEqual(
            sorted(k["case_id"] for k in self.key),
            sorted(f"x{i:02d}" for i in range(1, 150)),
        )

    def test_every_gap_fits_its_kind_and_no_game_is_nearly_decided(self):
        for k in self.key:
            wp = sorted(k["win_probability"].values(), reverse=True)
            gap = (wp[0] - wp[1]) * 100
            kind = "close" if gap < 2 else "clear" if gap >= 5 else "between"
            self.assertEqual(kind, k["kind"], k["case_id"])
            self.assertTrue(0.05 <= wp[0] <= 0.95, k["case_id"])
            self.assertEqual(
                k["best_action"],
                max(k["win_probability"], key=k["win_probability"].get),
            )

    def test_each_play_comes_in_every_order(self):
        usual = {c["case_id"]: c["actions"] for c in self.files["cases.json"]}
        two = {i for i, a in usual.items() if len(a) == 2}
        three = set(usual) - two
        self.assertEqual((len(two), len(three)), (50, 99))
        reordered = {
            c["case_id"]: c["actions"] for c in self.files["cases_reordered.json"]
        }
        self.assertEqual(set(reordered), two)
        for case_id, actions in reordered.items():
            self.assertEqual(actions, usual[case_id][::-1])
        for number, name in ((2, "cases_rotation2.json"), (3, "cases_rotation3.json")):
            turned = {c["case_id"]: c["actions"] for c in self.files[name]}
            self.assertEqual(set(turned), three)
            for case_id, actions in turned.items():
                k = number - 1
                self.assertEqual(actions, usual[case_id][k:] + usual[case_id][:k])

    def test_every_file_holds_the_five_conditions_in_its_own_order(self):
        for name, cases in self.files.items():
            for c in cases:
                for condition in CONDITIONS:
                    prompt = c["prompts"][condition]
                    reply = " | ".join(f'"{a}"' for a in c["actions"])
                    self.assertEqual(
                        prompt.count(reply), 1, (name, c["case_id"], condition)
                    )

    def test_the_new_prompts_have_the_same_lines_as_the_earlier_ones(self):
        old = load("cases_200", "cases.json") + load("cases_between", "cases.json")
        for condition in CONDITIONS:
            lines = {line for c in old for line in shape(c["prompts"][condition])}
            for c in self.files["cases.json"]:
                new = set(shape(c["prompts"][condition])) - lines
                self.assertFalse(new, (c["case_id"], condition, sorted(new)))

    def test_no_prompt_names_a_game_or_a_season(self):
        games = {k["game_id"] for k in self.key}
        teams = {part for g in games for part in g.split("_")[2:]}
        for cases in self.files.values():
            for c in cases:
                for condition in CONDITIONS:
                    prompt = c["prompts"][condition]
                    self.assertNotIn("2026", prompt)
                    self.assertFalse(
                        [t for t in teams if re.search(rf"\b{t}\b", prompt)]
                    )


if __name__ == "__main__":
    unittest.main()
