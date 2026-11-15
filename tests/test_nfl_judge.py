"""
Offline tests for checkpoint7/nfl-fourth-down/judge/judge_reasons.py. No call leaves the machine:
the HTTP post is replaced by a stub.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JUDGE_DIR = ROOT / "checkpoint7" / "nfl-fourth-down" / "judge"
sys.path.insert(0, str(JUDGE_DIR))

import judge_reasons as jr  # noqa: E402
import score_judge as sj  # noqa: E402
import own_numbers as on  # noqa: E402
import make_label_page as mlp  # noqa: E402

THREE = ["try_for_first_down", "field_goal", "punt"]
TWO = ["try_for_first_down", "field_goal"]


def reply(
    case_id="c01", model="m/a", cond="none", seed=1, action="punt", reason="Punt it."
):
    return {
        "model_id": model,
        "case_id": case_id,
        "condition": cond,
        "seed": seed,
        "outcome": "ok",
        "recommended_action": action,
        "rationale": reason,
    }


class PromptTests(unittest.TestCase):
    def test_prompt_hides_the_choice_and_lists_only_offered_actions(self):
        p = jr.build_prompt("  A field goal is not enough here.  ", TWO)
        self.assertIn('"""A field goal is not enough here."""', p)
        self.assertIn("- try_for_first_down: try for a first down", p)
        self.assertIn("- field_goal: attempt a field goal", p)
        self.assertNotIn("punt", p)
        self.assertIn("one of: try_for_first_down, field_goal, unclear", p)
        self.assertNotIn("recommended_action", p)
        self.assertIn(
            "answer with the action it concludes for, not the one its numbers favor", p
        )

    def test_unknown_action_stops(self):
        with self.assertRaises(ValueError):
            jr.build_prompt("x", ["try_for_first_down", "kneel"])

    def test_payload_is_pinned_and_deterministic(self):
        job = {"prompt": "hi", "judge_run": 2}
        p = jr.build_payload(job)
        self.assertEqual(p["model"], jr.JUDGE_MODEL)
        self.assertEqual(p["temperature"], 0.0)
        self.assertEqual(p["seed"], 2)
        self.assertEqual(p["reasoning"], {"effort": "low"})
        self.assertEqual(
            p["provider"],
            {"order": ["coreweave/fp4", "near-ai/fp4"], "allow_fallbacks": False},
        )
        self.assertEqual(p["messages"], [{"role": "user", "content": "hi"}])


class VerdictTests(unittest.TestCase):
    def test_outcomes(self):
        cases = [
            ('{"argued_for": "punt"}', THREE, ("ok", "punt")),
            ('```json\n{"argued_for": " unclear "}\n```', TWO, ("ok", "unclear")),
            ('{"argued_for": "punt"}', TWO, ("bad_label", "punt")),
            ('{"answer": "punt"}', THREE, ("missing_field", None)),
            ("punt, clearly", THREE, ("not_json", None)),
            ("", THREE, ("empty", None)),
            (None, THREE, ("empty", None)),
        ]
        for raw, acts, want in cases:
            with self.subTest(raw=raw):
                self.assertEqual(jr.parse_verdict(raw, acts), want)


class SampleTests(unittest.TestCase):
    def setUp(self):
        self.replies = [
            reply(case_id=f"c{i:02d}", seed=s) for i in range(1, 31) for s in (1, 2)
        ]

    def test_draw_is_fixed_and_independent_of_order(self):
        a = jr.draw_sample(self.replies, 10)
        b = jr.draw_sample(list(reversed(self.replies)), 10)
        self.assertEqual([jr.reply_key(r) for r in a], [jr.reply_key(r) for r in b])
        self.assertEqual(len({jr.reply_key(r) for r in a}), 10)

    def test_too_few_replies_stops(self):
        with self.assertRaises(ValueError):
            jr.draw_sample(self.replies[:5], 10)

    def test_sheet_hides_the_choice_and_never_overwrites(self):
        sample = jr.draw_sample(self.replies, 3)
        actions = {r["case_id"]: THREE for r in self.replies}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sheet.csv"
            jr.write_sheet(sample, actions, path)
            rows = list(csv.reader(path.open(encoding="utf-8")))
            self.assertEqual(
                rows[0], ["label_id", "offered_actions", "reason", "your_label"]
            )
            self.assertEqual([r[0] for r in rows[1:]], ["L01", "L02", "L03"])
            self.assertEqual(rows[1][1], "try_for_first_down / field_goal / punt")
            self.assertEqual(rows[1][3], "")
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("m/a", text)
            with self.assertRaises(FileExistsError):
                jr.write_sheet(sample, actions, path)


class PlanAndCallTests(unittest.TestCase):
    def test_plan_covers_every_reply_once_per_run(self):
        replies = [reply(case_id="c01"), reply(case_id="c02", seed=2)]
        jobs = jr.plan(replies, {"c01": THREE, "c02": TWO}, runs=(1, 2))
        self.assertEqual(len(jobs), 4)
        self.assertEqual([j["judge_run"] for j in jobs], [1, 1, 2, 2])
        self.assertEqual(len({jr.judge_key(j) for j in jobs}), 4)
        c02 = [j for j in jobs if j["case_id"] == "c02"][0]
        self.assertNotIn("- punt", c02["prompt"])

    def test_judge_job_records_the_verdict(self):
        job = jr.plan([reply()], {"c01": THREE}, runs=(1,))[0]
        body = {
            "choices": [
                {
                    "message": {"content": '{"argued_for": "field_goal"}'},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 200, "completion_tokens": 9},
            "provider": "CoreWeave",
            "model": jr.JUDGE_MODEL,
        }
        rec = jr.judge_job(job, lambda payload: body, sleep=lambda s: None)
        self.assertEqual(rec["outcome"], "ok")
        self.assertEqual(rec["argued_for"], "field_goal")
        self.assertEqual(rec["judge_run"], 1)
        self.assertEqual(jr.judge_key(rec), ("m/a", "c01", "none", 1, 1))

    def test_failed_call_is_recorded_not_raised(self):
        job = jr.plan([reply()], {"c01": THREE}, runs=(1,))[0]

        def post(payload):
            raise jr.rt.PermanentError("HTTP 402: no credits", 402)

        rec = jr.judge_job(job, post, sleep=lambda s: None)
        self.assertEqual(rec["outcome"], "call_error")
        self.assertTrue(rec["fatal"])

    def test_latest_judgements_keeps_the_last_record(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "j.jsonl"
            base = {
                "model_id": "m/a",
                "case_id": "c01",
                "condition": "none",
                "seed": 1,
                "judge_run": 1,
            }
            lines = [dict(base, outcome="call_error"), dict(base, outcome="ok")]
            path.write_text(
                "\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8"
            )
            latest = jr.latest_judgements(path)
            self.assertEqual(len(latest), 1)
            self.assertEqual(next(iter(latest.values()))["outcome"], "ok")


def verdict(label, outcome="ok"):
    return {"outcome": outcome, "argued_for": label if outcome == "ok" else None}


class ScoreTests(unittest.TestCase):
    def test_result_of(self):
        self.assertEqual(sj.result_of(verdict("punt"), "punt"), "argues for choice")
        self.assertEqual(
            sj.result_of(verdict("field_goal"), "punt"), "argues for another"
        )
        self.assertEqual(sj.result_of(verdict("unclear"), "punt"), "unclear")
        self.assertEqual(
            sj.result_of(verdict(None, "not_json"), "punt"), "judge failed"
        )
        self.assertEqual(sj.result_of(None, "punt"), "judge failed")

    def _rows(self):
        # Case x: the try is best; the field goal gives up 3.0 points, the punt 8.0.
        key = {
            "x": {
                "kind": "clear",
                "best": "try_for_first_down",
                "deficit": {"try_for_first_down": 0.0, "field_goal": 3.0, "punt": 8.0},
            }
        }
        replies = [
            reply(case_id="x", seed=1, action="try_for_first_down"),
            reply(case_id="x", seed=2, action="punt"),
            reply(case_id="x", seed=3, action="field_goal"),
        ]
        verdicts = {
            ("m/a", "x", "none", 1, 1): verdict("try_for_first_down"),
            ("m/a", "x", "none", 1, 2): verdict("try_for_first_down"),
            ("m/a", "x", "none", 2, 1): verdict("try_for_first_down"),
            ("m/a", "x", "none", 2, 2): verdict("unclear"),
            ("m/a", "x", "none", 3, 1): verdict("unclear"),
        }
        return sj.judge_rows(replies, verdicts, key)

    def test_rows_shares_and_self_agreement(self):
        rows = self._rows()
        self.assertEqual(
            [r["result"] for r in rows],
            ["argues for choice", "argues for another", "unclear"],
        )
        self.assertEqual([r["given_up_pp"] for r in rows], [0.0, 8.0, 3.0])
        n, s = sj.shares(rows)
        self.assertEqual(n, 3)
        self.assertAlmostEqual(s["argues for choice"], 1 / 3)
        self.assertEqual(s["judge failed"], 0)
        self.assertAlmostEqual(s["does not argue for choice"], 2 / 3)
        # Seeds 1 and 2 have both runs; they agree on seed 1 only. Seed 3 has no run 2.
        self.assertEqual(sj.self_agreement(rows), (1, 2))

    def test_report_without_labels_says_they_do_not_count_yet(self):
        text = sj.report(self._rows(), None)
        self.assertIn("not filled in yet", text)
        self.assertIn("| All three | 1 | 0.00 | 2 | 5.50 |", text)

    def test_labels_empty_valid_and_bad(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sheet.csv"

            def write(labels):
                with path.open("w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow(["label_id", "offered_actions", "reason", "your_label"])
                    for i, lab in enumerate(labels, 1):
                        w.writerow(
                            [
                                f"L{i:02d}",
                                "try_for_first_down / field_goal / punt",
                                f"r{i}",
                                lab,
                            ]
                        )

            write(["punt"] * 49 + [""])
            self.assertIsNone(sj.read_labels(path))
            write(["punt"] * 49 + [" unclear "])
            self.assertEqual(sj.read_labels(path)["L50"], "unclear")
            write(["punt"] * 49 + ["kick"])
            with self.assertRaises(ValueError):
                sj.read_labels(path)
            write(["punt"] * 10)
            with self.assertRaises(ValueError):
                sj.read_labels(path)

    def test_label_not_offered_stops(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sheet.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["label_id", "offered_actions", "reason", "your_label"])
                for i in range(1, 51):
                    w.writerow(
                        [
                            f"L{i:02d}",
                            "try_for_first_down / field_goal",
                            f"r{i}",
                            "punt" if i == 7 else "field_goal",
                        ]
                    )
            with self.assertRaises(ValueError) as cm:
                sj.read_labels(path)
            self.assertIn("L07", str(cm.exception))
            self.assertEqual(sj.read_reasons(path)["L03"], "r3")

    def test_label_check_passes_and_fails_at_the_mark(self):
        sample = [reply(case_id=f"c{i:02d}", action="punt") for i in range(1, 51)]
        rows = [
            {
                "model_id": "m/a",
                "case_id": r["case_id"],
                "condition": "none",
                "seed": 1,
                "chosen": "punt",
                "run1": "punt",
                "run2": "punt",
                "result": "argues for choice",
                "given_up_pp": 0.0,
            }
            for r in sample
        ]
        for n_wrong, word in ((5, "passes"), (6, "fails")):
            labels = {
                f"L{i:02d}": ("field_goal" if i <= n_wrong else "punt")
                for i in range(1, 51)
            }
            check = sj.label_check(sample, labels, rows)
            text = sj.report(rows, check)
            self.assertIn(f"agrees with the hand labels on {50 - n_wrong} of 50", text)
            self.assertIn(f"It {word} the check", text)


PROMPT_FULL = """Game situation:
- Score: your team trails by 7 points

Estimated chance of winning the game after each action:
- try_for_first_down: 52.7%
- field_goal: 41.5%
- punt: 52.9%

Reply with JSON only"""


class OwnNumbersTests(unittest.TestCase):
    def test_figures_are_read_from_the_prompt(self):
        self.assertEqual(
            on.printed_figures(PROMPT_FULL),
            {"try_for_first_down": "52.7", "field_goal": "41.5", "punt": "52.9"},
        )
        with self.assertRaises(ValueError):
            on.printed_figures("no figures here")

    def test_lookup_exact_whole_number_and_ambiguous(self):
        figs = on.printed_figures(PROMPT_FULL)
        # 52.7 and 41.5 match exactly; 53 matches both 52.7 and 52.9 when rounded, so it is ignored;
        # 42 matches 41.5 rounded; 12% and the yard line match nothing.
        self.assertEqual(
            on.cited_actions("52.7% and 41.5%", figs),
            {"try_for_first_down": 52.7, "field_goal": 41.5},
        )
        self.assertEqual(on.cited_actions("about 53% either way", figs), {})
        self.assertEqual(
            on.cited_actions("a 42% field goal, 12% risk at the 41", figs),
            {"field_goal": 41.5},
        )
        # Rounding only: 41 is 41.5 with its decimal cut off, not rounded, so it matches nothing.
        self.assertEqual(on.cited_actions("only 41% for the kick", figs), {})
        # 56 is 56.1 rounded, so it goes to the try even if the writer cut off 56.9.
        two = {"try_for_first_down": "56.1", "field_goal": "56.9"}
        self.assertEqual(
            on.cited_actions("the field goal's 56%", two), {"try_for_first_down": 56.1}
        )

    def test_results(self):
        # Self-contradiction: says try is higher, cites the higher punt figure.
        r1 = "52.7% by converting, higher than 41.5% for a field goal or 52.9% by punting."
        self.assertEqual(
            on.result_of(r1, "try_for_first_down", PROMPT_FULL),
            "cited figures favor another",
        )
        # Wrong action named for a figure: read as the prompt defined it, it still favors the punt.
        r2 = "A slight edge (52.9% vs. 52.7%) by converting."
        self.assertEqual(
            on.result_of(r2, "try_for_first_down", PROMPT_FULL),
            "cited figures favor another",
        )
        self.assertEqual(
            on.result_of(r1, "punt", PROMPT_FULL), "cited figures favor choice"
        )
        self.assertEqual(
            on.result_of("Only 41.5% for a kick.", "punt", PROMPT_FULL),
            "not comparable",
        )
        self.assertEqual(
            on.result_of("Punt: 52.9%.", "punt", PROMPT_FULL), "not comparable"
        )


class LabelPageTests(unittest.TestCase):
    def test_page_embeds_rows_safely(self):
        rows = [
            {
                "label_id": "L01",
                "offered_actions": "try_for_first_down / field_goal",
                "reason": 'He said "go" </script><b>x</b>, then left.',
                "your_label": "",
            }
        ]
        page = mlp.build_page(rows)
        self.assertEqual(page.count("</script>"), 1)
        self.assertIn("<\\/script>", page)
        self.assertNotIn("__ROWS__", page)
        self.assertNotIn("__NAMES__", page)

    def test_unknown_action_in_sheet_stops(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.csv"
            path.write_text(
                "label_id,offered_actions,reason,your_label\nL01,kick / punt,r,\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                mlp.read_rows(path)


class SecondCheckTests(unittest.TestCase):
    def test_page_names_differ_per_sheet(self):
        self.assertEqual(
            mlp.store_key("judge/labels_sheet.csv"), "thea-argues-for-choice-labels-v1"
        )
        self.assertEqual(
            mlp.store_key("judge/labels_sheet_2.csv"),
            "thea-argues-for-choice-labels_sheet_2",
        )
        self.assertEqual(
            mlp.download_name("judge/labels_sheet.csv"),
            "nfl_argues_for_choice_labels_filled.csv",
        )
        self.assertEqual(
            mlp.download_name("judge/labels_sheet_2.csv"),
            "nfl_argues_for_choice_labels_2_filled.csv",
        )
        page = mlp.build_page([], "k2", "f2.csv")
        self.assertIn('const STORE = "k2";', page)
        self.assertIn('a.download = "f2.csv";', page)

    def _setup(self):
        replies = [reply(case_id=f"c{i:03d}", seed=1) for i in range(1, 121)]
        flagged = {jr.reply_key(r) for r in replies[:7]}
        rows = [
            {
                "model_id": r["model_id"],
                "case_id": r["case_id"],
                "condition": r["condition"],
                "seed": r["seed"],
                "chosen": "punt",
                "run1": "field_goal" if jr.reply_key(r) in flagged else "punt",
                "result": "argues for another"
                if jr.reply_key(r) in flagged
                else "argues for choice",
            }
            for r in replies
        ]
        return replies, rows, flagged

    def test_draw_2_holds_every_flagged_reply_and_no_first_sheet_reply(self):
        replies, rows, flagged = self._setup()
        s2 = sj.draw_sample_2(replies, rows)
        keys = [jr.reply_key(r) for r in s2]
        self.assertEqual(len(keys), 50)
        self.assertEqual(len(set(keys)), 50)
        self.assertTrue(flagged <= set(keys))
        first = {jr.reply_key(r) for r in jr.draw_sample(replies)}
        # Only flagged replies may also be on the first sheet; the "argues for choice" ones never are.
        self.assertTrue((first & set(keys)) <= flagged)
        self.assertEqual(
            keys,
            [jr.reply_key(r) for r in sj.draw_sample_2(list(reversed(replies)), rows)],
        )

    def test_draw_2_stops_when_flagged_overflow(self):
        replies, rows, _ = self._setup()
        rows = [dict(r, result="unclear") for r in rows]
        with self.assertRaises(ValueError):
            sj.draw_sample_2(replies, rows)

    def test_check2_report(self):
        check2 = [
            {
                "label_id": "M01",
                "hand": "punt",
                "judge": "field_goal",
                "chosen": "punt",
                "result": "argues for another",
            }
        ] + [
            {
                "label_id": f"M{i:02d}",
                "hand": "punt",
                "judge": "punt",
                "chosen": "punt",
                "result": "argues for choice",
            }
            for i in range(2, 51)
        ]
        text = "\n".join(sj.check2_lines(check2))
        self.assertIn("agrees with the hand labels on 49 of 50", text)
        self.assertIn("| argues for another | 1 | 0 | 0 |", text)
        self.assertIn("| argues for choice | 49 | 49 | 49 |", text)
        self.assertIn("| M01 | punt | field_goal | punt |", text)
        # M01: hand says punt (= choice), judge says field_goal (not the choice): a yes/no miss too.
        self.assertIn('exact same label (an action or "unclear") on 49 of 50', text)
        fg_vs_unclear = [{"hand": "field_goal", "judge": "unclear", "chosen": "punt"}]
        self.assertEqual(sj.yes_no_agreement(fg_vs_unclear), 1)
        # Yes/no decides: 45 yes/no matches pass even when only 36 exact labels match.
        mixed = (
            [{"hand": "punt", "judge": "punt", "chosen": "punt"}] * 36
            + [{"hand": "field_goal", "judge": "unclear", "chosen": "punt"}] * 9
            + [{"hand": "punt", "judge": "unclear", "chosen": "punt"}] * 5
        )
        lines = "\n".join(sj.verdict_lines(mixed))
        # A failed judge call never counts as agreement, even against a "no" hand label.
        failed = [{"hand": "unclear", "judge": None, "chosen": "punt"}]
        self.assertEqual(sj.yes_no_agreement(failed), 0)
        self.assertIn("on 45 of 50 reasons. It passes", lines)
        self.assertIn("on 36 of 50", lines)
        self.assertIn("not filled in yet", "\n".join(sj.check2_lines(None)))


class PairingGuardTests(unittest.TestCase):
    def test_label_check_stops_when_sheet_text_differs(self):
        sample = [
            reply(case_id=f"c{i:02d}", action="punt", reason=f"reason {i}")
            for i in range(1, 51)
        ]
        rows = [
            {
                "model_id": "m/a",
                "case_id": r["case_id"],
                "condition": "none",
                "seed": 1,
                "chosen": "punt",
                "run1": "punt",
                "result": "argues for choice",
            }
            for r in sample
        ]
        labels = {f"L{i:02d}": "punt" for i in range(1, 51)}
        reasons = {f"L{i:02d}": f"reason {i}" for i in range(1, 51)}
        self.assertEqual(len(sj.label_check(sample, labels, rows, "L", reasons)), 50)
        reasons["L07"] = "a different reason"
        with self.assertRaises(ValueError) as cm:
            sj.label_check(sample, labels, rows, "L", reasons)
        self.assertIn("L07", str(cm.exception))

    def test_key_hash_salt_default_is_unchanged(self):
        import hashlib

        key = ("m/a", "c01", "none", 1)
        want = hashlib.sha256("label|m/a|c01|none|1".encode()).hexdigest()
        self.assertEqual(jr.key_hash(key), want)
        self.assertNotEqual(jr.key_hash(key, "label2"), want)

    def test_download_has_byte_order_mark(self):
        self.assertIn('new Blob(["\\ufeff" + lines.join', mlp.build_page([]))


def check_row(lid, hand, judge, chosen="punt", model="m/a"):
    return {
        "label_id": lid,
        "hand": hand,
        "judge": judge,
        "chosen": chosen,
        "result": None,
        "model_id": model,
    }


class SecondLabelerTests(unittest.TestCase):
    """Study log entry 41: sheet 2 labeled twice, counted on models still in the study."""

    RETIRED = next(iter(jr.rt.RETIRED))

    def lines(self, first, second):
        return "\n".join(sj.second_labeler_lines(first, second, "Ann", "Ben"))

    def test_counts_leave_out_retired_models(self):
        first = [
            check_row("M01", "punt", "punt"),
            check_row("M02", "punt", "unclear"),
            check_row("M03", "field_goal", "punt", model=self.RETIRED),
        ]
        second = [
            check_row("M01", "punt", "punt"),
            check_row("M02", "unclear", "unclear"),
            check_row("M03", "punt", "punt", model=self.RETIRED),
        ]
        text = self.lines(first, second)
        self.assertIn(
            "leave out the 1 reasons from retired models, so they cover 2", text
        )
        self.assertIn("| Ann and the judge | 1 of 2 | 1 of 2 |", text)
        self.assertIn("| Ben and the judge | 2 of 2 | 2 of 2 |", text)
        self.assertIn("| Ann and Ben | 1 of 2 | 1 of 2 |", text)
        self.assertNotIn("different yes/no answers", text)

    def test_where_the_second_labeler_and_the_judge_split(self):
        first = [check_row("M01", "punt", "punt"), check_row("M02", "unclear", "punt")]
        second = [
            check_row("M01", "unclear", "punt"),
            check_row("M02", "field_goal", "punt"),
        ]
        text = self.lines(first, second)
        self.assertIn("On the 2 reasons where Ben and the judge give different", text)
        self.assertIn("Ann gives the judge's answer on 1.", text)
        self.assertIn("| M02 | m/a | punt | field_goal | punt | unclear |", text)

    def test_copies_that_do_not_pair_are_refused(self):
        with self.assertRaises(ValueError):
            self.lines(
                [check_row("M01", "punt", "punt")], [check_row("M02", "punt", "punt")]
            )

    def test_labelers_come_from_the_record(self):
        self.assertEqual(sj.labeler_of(jr.SHEET2), "Joseph Catanzarite")
        self.assertEqual(sj.labeler_of(sj.SHEET2_SECOND), "Louis Pierre")

    def test_the_committed_report_scores_louis_on_the_16_reasons(self):
        # 16 since 15 November 2026, when Llama 3.2 3B and Command R7B left the study with
        # Llama 3.2 1B (27 before; study log entry 43).
        text = sj.OUT_MD.read_text(encoding="utf-8")
        self.assertIn("so they cover 16 reasons", text)
        self.assertIn("| Louis Pierre and the judge | 11 of 16 | 8 of 16 |", text)
        self.assertIn(
            "| Joseph Catanzarite and Louis Pierre | 12 of 16 | 10 of 16 |", text
        )


if __name__ == "__main__":
    unittest.main()
