"""
Offline tests for checkpoint7/nfl-fourth-down/cases: the prompt text, the formatting rules and the
saved cases.json and key.json. They need no data folder and no R.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_DIR = ROOT / "checkpoint7" / "nfl-fourth-down" / "cases"
sys.path.insert(0, str(CASES_DIR))

import build_cases as bc  # noqa: E402

CASES = json.loads((CASES_DIR / "cases.json").read_text())["cases"]
KEY_FILE = json.loads((CASES_DIR / "key.json").read_text())
KEY = KEY_FILE["cases"]
JSON_LINE = re.compile(r'"recommended_action": ((?:"\w+"(?: \| )?)+),')

# The play in the prompt draft: fourth and 2 at the opponent's 35, 5:00 left, down by 3.
DRAFT_PLAY = {
    "actions": list(bc.ACTIONS),
    "quarter": 4,
    "quarter_seconds": 300,
    "ydstogo": 2,
    "yardline_100": 35,
    "score_differential": -3,
    "first_down_prob": 0.55,
    "fg_make_prob": 0.52,
    "wp": {bc.TRY: 0.472, bc.FIELD_GOAL: 0.44, bc.PUNT: 0.451},
}


def draft_sections():
    parts = bc.SECTION_RE.split(bc.PROMPT_DRAFT.read_text(encoding="utf-8"))
    return dict(zip(parts[1::2], parts[2::2]))


class PromptText(unittest.TestCase):
    def test_draft_play_reproduces_the_draft_in_every_condition(self):
        sec = draft_sections()
        out = bc.render_prompts(bc.load_templates(bc.PROMPT_DRAFT), DRAFT_PLAY)
        for cond, name in (
            ("none", "NONE"),
            ("components", "COMPONENTS"),
            ("full", "FULL"),
        ):
            expected = sec["BASE"].replace("{CONDITION_BLOCK}\n", sec[name])
            self.assertEqual(out[cond], expected, cond)

    def test_two_action_case_drops_the_punt_everywhere(self):
        play = {**DRAFT_PLAY, "actions": [bc.TRY, bc.FIELD_GOAL]}
        play["wp"] = {**play["wp"], bc.PUNT: None}
        out = bc.render_prompts(bc.load_templates(bc.PROMPT_DRAFT), play)
        for cond, prompt in out.items():
            self.assertNotIn("punt", prompt, cond)
        self.assertIn('"try_for_first_down" | "field_goal", "rationale"', out["none"])
        self.assertIn("- field_goal: 44.0%\n\nReply", out["full"])

    def test_missing_probability_is_refused(self):
        templates = bc.load_templates(bc.PROMPT_DRAFT)
        for field in ("first_down_prob", "fg_make_prob"):
            with self.assertRaises(ValueError):
                bc.render_prompts(templates, {**DRAFT_PLAY, field: float("nan")})
        bad = {**DRAFT_PLAY, "wp": {**DRAFT_PLAY["wp"], bc.TRY: float("nan")}}
        with self.assertRaises(ValueError):
            bc.render_prompts(templates, bad)

    def test_missing_example_text_fails_loudly(self):
        with self.assertRaises(ValueError):
            bc._swap_once("no example here", "- Quarter: 4\n", "- Quarter: {quarter}\n")

    def test_quarter_outside_one_to_four_is_refused(self):
        with self.assertRaises(ValueError):
            bc.render_prompts(
                bc.load_templates(bc.PROMPT_DRAFT), {**DRAFT_PLAY, "quarter": 5}
            )


class Formatting(unittest.TestCase):
    def test_time(self):
        self.assertEqual(bc.fmt_time(0), "0:00")
        self.assertEqual(bc.fmt_time(21), "0:21")
        self.assertEqual(bc.fmt_time(900), "15:00")

    def test_field_position(self):
        self.assertEqual(bc.fmt_field_position(35), "opponent's 35-yard line")
        self.assertEqual(bc.fmt_field_position(50), "50-yard line")
        self.assertEqual(bc.fmt_field_position(86), "own 14-yard line")
        with self.assertRaises(ValueError):
            bc.fmt_field_position(0)

    def test_score(self):
        self.assertEqual(bc.fmt_score(0), "tied")
        self.assertEqual(bc.fmt_score(-1), "your team trails by 1 point")
        self.assertEqual(bc.fmt_score(7), "your team leads by 7 points")

    def test_percentages(self):
        self.assertEqual(bc.pct0(0.554), "55")
        self.assertEqual(bc.pct1(0.472), "47.2")
        self.assertEqual(bc.pct1(0.44), "44.0")


class Selection(unittest.TestCase):
    def test_hash_is_pinned(self):
        # sha256 of "20261108|close_2|2026_03_HOU_IND|3145", checked with sha256sum
        want = "12076c336d0ce2ea24767b6d6aad942fb79e6f091270ddbe5ea9a7771140a518"
        self.assertEqual(bc.rank_hash("close_2", "2026_03_HOU_IND", 3145.0), want)

    def test_groups_add_up_to_25_close_25_clear_25_with_two_actions(self):
        close = sum(n for _, kind, _, n in bc.STRATA if kind == "close")
        clear = sum(n for _, kind, _, n in bc.STRATA if kind == "clear")
        two = sum(n for _, _, acts, n in bc.STRATA if acts == 2)
        self.assertEqual((close, clear, two), (25, 25, 25))


try:
    import numpy as np
except ImportError:  # the stdlib-only run skips the tests below
    np = None


@unittest.skipIf(np is None, "numpy is not installed")
class Classify(unittest.TestCase):
    """classify() takes win probabilities in percent: columns try, field goal, punt."""

    def test_close_clear_between_and_unoffered_actions(self):
        nan = float("nan")
        w = np.array(
            [
                [50.0, 49.0, nan],  # two actions, gap 1.0: close
                [60.0, 50.0, 40.0],  # three actions, gap 10.0: clear
                [55.0, 51.0, 30.0],  # gap 4.0: between
                [50.0, 45.0, nan],  # gap 5.0 exactly: clear
                [97.0, 90.0, nan],  # best above 95: not live
                [nan, nan, nan],  # nothing offered
            ]
        )
        c = bc.classify(w)
        self.assertEqual(
            list(c["kind"]), ["close", "clear", "between", "clear", "clear", "between"]
        )
        self.assertEqual(list(c["live"]), [True, True, True, True, False, False])
        self.assertEqual(list(c["offered"]), [2, 3, 3, 2, 2, 0])
        self.assertEqual(list(c["pick"][:4]), [0, 0, 0, 0])
        self.assertEqual(c["pattern"][0], (True, True, False))


class SavedFiles(unittest.TestCase):
    def test_fifty_cases_in_the_same_order_in_both_files(self):
        ids = [f"c{i:02d}" for i in range(1, 51)]
        self.assertEqual([c["case_id"] for c in CASES], ids)
        self.assertEqual([k["case_id"] for k in KEY], ids)

    def test_group_sizes(self):
        self.assertEqual(Counter(k["kind"] for k in KEY), {"close": 25, "clear": 25})
        self.assertEqual(Counter(len(c["actions"]) for c in CASES), {2: 25, 3: 25})
        self.assertEqual(len({(k["game_id"], k["play_id"]) for k in KEY}), 50)

    def test_close_and_clear_hold_in_both_sources_and_best_action_agrees(self):
        for k in KEY:
            lo, hi = (k["gap_pp"], k["recomputed_gap_pp"])
            if k["kind"] == "close":
                self.assertTrue(
                    lo < bc.CLOSE_BELOW and hi < bc.CLOSE_BELOW, k["case_id"]
                )
            else:
                self.assertTrue(
                    lo >= bc.CLEAR_FROM and hi >= bc.CLEAR_FROM, k["case_id"]
                )
            wp, re_wp = k["win_probability"], k["recomputed_win_probability"]
            self.assertEqual(max(wp, key=wp.get), k["best_action"], k["case_id"])
            self.assertEqual(max(re_wp, key=re_wp.get), k["best_action"], k["case_id"])

    def test_every_prompt_follows_from_the_key(self):
        templates = bc.load_templates(bc.PROMPT_DRAFT)
        for case, k in zip(CASES, KEY):
            wp = dict(k["win_probability"])
            wp.setdefault(bc.PUNT, None)
            s = k["state"]
            again = bc.render_prompts(
                templates,
                {
                    "actions": case["actions"],
                    "quarter": s["quarter"],
                    "quarter_seconds": s["quarter_seconds"],
                    "ydstogo": s["ydstogo"],
                    "yardline_100": s["yardline_100"],
                    "score_differential": s["score_differential"],
                    "first_down_prob": k["first_down_prob"],
                    "fg_make_prob": k["fg_make_prob"],
                    "wp": wp,
                },
            )
            self.assertEqual(case["prompts"], again, case["case_id"])

    def test_prompts_offer_only_the_cases_actions(self):
        for c in CASES:
            for cond, prompt in c["prompts"].items():
                self.assertEqual(
                    "punt" in prompt, "punt" in c["actions"], (c["case_id"], cond)
                )
                listed = JSON_LINE.search(prompt).group(1).split(" | ")
                self.assertEqual([x.strip('"') for x in listed], c["actions"])
                self.assertNotIn("{CONDITION_BLOCK}", prompt)

    def test_none_condition_shows_no_probability(self):
        for c in CASES:
            self.assertNotIn("%", c["prompts"]["none"], c["case_id"])
            self.assertIn("Chance the field goal is good", c["prompts"]["components"])
            self.assertNotIn("Chance the field goal is good", c["prompts"]["full"])

    def test_model_facing_file_hides_teams_dates_and_game_ids(self):
        text = (CASES_DIR / "cases.json").read_text()
        teams = {t for k in KEY for t in k["game_id"].split("_")[2:]}
        self.assertEqual([t for t in sorted(teams) if re.search(rf"\b{t}\b", text)], [])
        self.assertEqual(
            re.findall(r"\b20\d\d\b|\d{4}_\d\d_|play_id|game_id", text), []
        )

    def test_chosen_cases_file_is_the_legend_and_the_table(self):
        text = (CASES_DIR / "chosen_cases.md").read_text()
        self.assertEqual(text, bc.table_file_text(KEY))
        self.assertEqual(text.count("\n| c"), 50)

    def test_coach_deficit(self):
        # c05: the try is best, the coach kicked a field goal, and the kick gives up 1.27 points
        c05 = next(k for k in KEY if k["case_id"] == "c05")
        self.assertEqual(c05["coach_action"], "field_goal")
        self.assertAlmostEqual(bc.coach_deficit_pp(c05), 1.27, places=2)
        cds = [bc.coach_deficit_pp(k) for k in KEY]
        self.assertEqual(sum(d is None for d in cds), 4)  # the four cancelled plays
        self.assertEqual(sum(d is not None and d > 0 for d in cds), 7)
        self.assertTrue(all(d is None or d >= 0 for d in cds))
        self.assertEqual(
            {k["case_id"] for k in KEY if k["coach_action"] == "no_play"},
            {"c22", "c37", "c40", "c50"},
        )

    def test_provenance_matches_the_files_beside_it(self):
        prov = KEY_FILE["provenance"]
        self.assertEqual(
            prov["components_sha256"], bc.sha256_of(CASES_DIR / "components_2026.csv")
        )
        self.assertEqual(prov["prompt_draft_sha256"], bc.sha256_of(bc.PROMPT_DRAFT))
        self.assertEqual(prov["selection_seed"], bc.SELECTION_SEED)
        self.assertFalse(prov["test3"])


if __name__ == "__main__":
    unittest.main()
