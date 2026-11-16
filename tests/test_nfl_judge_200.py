"""
Offline tests for the wrong-and-best-choice table of judge/judge_200.py. No model call is made.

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

import judge_200 as j2  # noqa: E402
import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402

CONTROL = next(iter(sc.CONTROL))
REASONING = next(m for m in sc.LISTED["reasoning"] if m != CONTROL)
OTHER_SMALL = next(m for m in sc.LISTED["small"] if m not in rt.RETIRED)


def row(model, given_up, result="argues for choice"):
    return {"model_id": model, "given_up_pp": given_up, "result": result}


class TestChoiceGroups(unittest.TestCase):
    def test_groups_cover_every_model_once_apart_from_the_two_small_rows(self):
        groups = dict(j2.choice_groups())
        kept, small = list(groups.values())[:2]
        self.assertEqual(small - kept, small & rt.RETIRED)
        self.assertEqual(len(small & rt.RETIRED), 3)
        rest = [m for ms in list(groups.values())[1:] for m in ms]
        listed = [m for g in j2.GROUPS for m in sc.LISTED[g]]
        self.assertEqual(sorted(rest), sorted(listed))

    def test_control_stands_apart_from_the_reasoning_models(self):
        groups = dict(j2.choice_groups())
        self.assertNotIn(CONTROL, groups[sc.GROUP_NAMES["reasoning"]])
        self.assertEqual(groups[sc.CONTROL[CONTROL]], {CONTROL})

    def test_group_still_in_the_study_comes_first(self):
        label, models = j2.choice_groups()[0]
        self.assertEqual(label, f"{sc.IN_STUDY_SMALL} (4)")
        self.assertFalse(models & rt.RETIRED)


class TestChoiceSplit(unittest.TestCase):
    def test_wrong_and_best_choices_are_counted_apart(self):
        rows = [
            row(OTHER_SMALL, 1.5),
            row(OTHER_SMALL, 0.4, "argues for another"),
            row(OTHER_SMALL, 0.0),
            row(sc.LLAMA_1B, 2.0, "unclear"),
        ]
        lines = j2.choice_split(rows).splitlines()
        without = next(x for x in lines if x.startswith(f"| {sc.IN_STUDY_SMALL}"))
        seven = next(x for x in lines if x.startswith(f"| {sc.GROUP_NAMES['small']} |"))
        self.assertIn("| 1 of 2 (50.0%) | 1 of 1 (100.0%) |", without)
        self.assertIn("| 1 of 3 (33.3%) | 1 of 1 (100.0%) |", seven)

    def test_an_empty_group_prints_a_dash(self):
        lines = j2.choice_split([row(REASONING, 0.0)]).splitlines()
        large = next(x for x in lines if x.startswith(f"| {sc.GROUP_NAMES['large']} |"))
        self.assertIn("| 0 of 0 (—) | 0 of 0 (—) |", large)
        reasoning = next(
            x for x in lines if x.startswith(f"| {sc.GROUP_NAMES['reasoning']} |")
        )
        self.assertIn("| 0 of 0 (—) | 1 of 1 (100.0%) |", reasoning)


if __name__ == "__main__":
    unittest.main()
