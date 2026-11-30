"""
Offline tests for system G: system C's prompt plus Lu Zhu's expected points and risk labels.

system_g/build_g_inputs.py builds G's inputs from checkpoint8/risk_assessment and writes a
"risk" prompt into every case file, and a "risk_no_labels" prompt that leaves out the two risk
labels. These tests check that the committed files equal a fresh rebuild, that the 200 test
plays match Lu's own test_cases.json, and that the runner sends either prompt only when asked.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "system_g"))

import build_g_inputs as g  # noqa: E402
import run_trial as rt  # noqa: E402

C33_LINES = """Estimates from a statistical model:
- Chance of making the first down: 23%
- Chance the field goal is good: 88%
- Expected points after a try for a first down: 1.19
- Expected points after a field goal: 2.63

Expected points definition: Expected signed points from the next scoring event before the current half ends; positive favors the deciding team.

Risk assessment from fixed rules:
- Need to take risk: high. Trailing by 4 points with 0:22 left in the 4th quarter (at most 300); limited time creates high catch-up pressure.
- Capacity to absorb risk: low. After conceding 7 points, the team would trail by 11; no lead would remain to protect.

Reply with JSON only"""


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


class SystemGInputTests(unittest.TestCase):
    def setUp(self):
        self.blocks = json.loads(g.G_INPUTS.read_text(encoding="utf-8"))["cases"]

    def test_inputs_cover_449_plays_and_equal_a_fresh_build(self):
        self.assertEqual(len(self.blocks), 449)
        self.assertEqual(g.g_inputs(), self.blocks)

    def test_the_200_test_plays_equal_lus_test_cases(self):
        lu = {c["case_id"]: c["risk_assessment"] for c in load(g.LU_JSON_200)}
        self.assertEqual({c: self.blocks[c] for c in lu}, lu)

    def test_every_block_has_expected_points_and_both_labels(self):
        levels = {"low", "neutral", "high"}
        for case, block in self.blocks.items():
            self.assertIn(block["need_to_take_risk"]["level"], levels, case)
            self.assertIn(block["capacity_to_absorb_risk"]["level"], levels, case)
            self.assertTrue(block["expected_points_by_action"], case)


class SystemGPromptTests(unittest.TestCase):
    def setUp(self):
        self.blocks = json.loads(g.G_INPUTS.read_text(encoding="utf-8"))["cases"]

    def test_every_case_file_holds_a_risk_prompt_equal_to_a_fresh_build(self):
        n = 0
        for path in g.CASE_FILES:
            for case in load(path):
                expected = g.risk_prompt(case, self.blocks[case["case_id"]])
                self.assertEqual(
                    case["prompts"]["risk"], expected, (path.name, case["case_id"])
                )
                n += 1
        self.assertEqual(n, 1251)

    def test_play_c33_holds_the_approved_lines(self):
        c33 = next(
            c for c in load(STUDY / "cases_200" / "cases.json") if c["case_id"] == "c33"
        )
        self.assertIn(C33_LINES, c33["prompts"]["risk"])

    def test_the_risk_prompt_is_system_cs_prompt_plus_gs_lines(self):
        for path in g.CASE_FILES:
            for case in load(path):
                c_prompt, risk = case["prompts"]["components"], case["prompts"]["risk"]
                head, tail = c_prompt.split(g.REPLY)
                self.assertTrue(risk.startswith(head + "\n- Expected points after "))
                self.assertTrue(risk.endswith(g.REPLY + tail))

    def test_expected_points_follow_the_order_of_the_actions(self):
        for path in g.CASE_FILES:
            for case in load(path):
                lines = [
                    line
                    for line in case["prompts"]["risk"].splitlines()
                    if line.startswith("- Expected points after ")
                ]
                named = [
                    next(a for a, w in g.AFTER.items() if f"after {w}:" in line)
                    for line in lines
                ]
                self.assertEqual(named, case["actions"], (path.name, case["case_id"]))

    def test_gs_lines_name_no_win_probability(self):
        """G adds expected points and labels, never nfl4th's win probabilities (system D)."""
        for case, block in self.blocks.items():
            actions = list(block["expected_points_by_action"])
            self.assertNotIn("win", g.g_lines(actions, block).lower(), case)

    def test_a_prompt_without_the_estimates_is_refused(self):
        case = {
            "case_id": "x",
            "actions": ["punt"],
            "prompts": {"components": "no estimates"},
        }
        with self.assertRaises(ValueError):
            g.risk_prompt(case, next(iter(self.blocks.values())))


LABELS_HEAD = "\n\nRisk assessment from fixed rules:"


class NoLabelsPromptTests(unittest.TestCase):
    """G without its two risk labels (25 November 2026): the expected points alone."""

    def setUp(self):
        self.blocks = json.loads(g.G_INPUTS.read_text(encoding="utf-8"))["cases"]

    def test_every_case_file_holds_a_no_labels_prompt_equal_to_a_fresh_build(self):
        n = 0
        for path in g.CASE_FILES:
            for case in load(path):
                expected = g.no_labels_prompt(case, self.blocks[case["case_id"]])
                self.assertEqual(
                    case["prompts"][g.NO_LABELS], expected, (path.name, case["case_id"])
                )
                n += 1
        self.assertEqual(n, 1251)

    def test_the_no_labels_prompt_is_the_risk_prompt_without_the_labels(self):
        for path in g.CASE_FILES:
            for case in load(path):
                risk, bare = case["prompts"]["risk"], case["prompts"][g.NO_LABELS]
                labels = risk[risk.index(LABELS_HEAD) : risk.index(g.REPLY)]
                self.assertIn("- Need to take risk: ", labels)
                self.assertIn("- Capacity to absorb risk: ", labels)
                self.assertEqual(risk.replace(labels, "", 1), bare, (path.name, case["case_id"]))

    def test_the_no_labels_prompt_names_neither_label(self):
        for path in g.CASE_FILES:
            for case in load(path):
                bare = case["prompts"][g.NO_LABELS]
                self.assertIn("\nExpected points definition: ", bare)
                for words in ("risk assessment", "need to take risk", "capacity to absorb"):
                    self.assertNotIn(words, bare.lower(), (path.name, case["case_id"]))

    def test_play_c33_holds_the_approved_lines_without_the_labels(self):
        c33 = next(
            c for c in load(STUDY / "cases_200" / "cases.json") if c["case_id"] == "c33"
        )
        lines = C33_LINES[: C33_LINES.index(LABELS_HEAD)] + g.REPLY
        self.assertIn(lines, c33["prompts"][g.NO_LABELS])


class RunnerConditionTests(unittest.TestCase):
    def test_g_runs_only_when_named(self):
        for cond in ("risk", g.NO_LABELS):
            self.assertNotIn(cond, rt.CONDITIONS)
            self.assertIn(cond, rt.EXTRA_CONDITIONS)

    def test_the_runner_loads_and_plans_g_from_every_case_file(self):
        for cond in ("risk", g.NO_LABELS):
            for path in g.CASE_FILES:
                cases = rt.load_cases(path, (cond,))
                jobs = rt.plan(cases, rt.ACTIVE_MODELS[:1], (cond,), (1,))
                self.assertEqual(len(jobs), len(cases))
                self.assertTrue(all(j["condition"] == cond for j in jobs))
                self.assertEqual(jobs[0]["prompt"], cases[0]["prompts"][cond])

    def test_a_file_without_g_prompts_is_refused_for_g(self):
        import tempfile

        case = load(STUDY / "cases_200" / "cases.json")[0]
        del case["prompts"]["risk"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cases.json"
            path.write_text(json.dumps({"cases": [case]}), encoding="utf-8")
            self.assertEqual(len(rt.load_cases(path)), 1)
            with self.assertRaises(ValueError):
                rt.load_cases(path, ("risk",))


if __name__ == "__main__":
    unittest.main()
