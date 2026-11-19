"""
Tests for all_replies/build_all_replies.py, which gathers every model reply of the NFL
fourth-down study into results/all_replies.csv. The unit tests use hand-made records in a
temporary folder; the last class reads the committed run files.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "all_replies"))

import build_all_replies as ar  # noqa: E402

TRY, FG = "try_for_first_down", "field_goal"
KEY = {
    "c01": {"best": FG, "kind": "close", "deficit": {TRY: 1.5, FG: 0.0}, "coach": TRY}
}
PLAYS = {
    "c01": {
        "game_id": "g",
        "play_id": 7,
        "quarter": 1,
        "quarter_seconds": 300,
        "ydstogo": 4,
        "yardline_100": 30,
        "score_differential": 0,
        "actions_offered": f"{FG} / {TRY}",
        "coach_action": TRY,
    }
}


def record(
    model="m/small", condition="none", seed=1, outcome="ok", action=FG, time="t1"
):
    return {
        "model_id": model,
        "case_id": "c01",
        "condition": condition,
        "seed": seed,
        "outcome": outcome,
        "recommended_action": action,
        "timestamp": time,
        "input_tokens": 100,
        "elapsed_s": 0.5,
    }


class RowsTest(unittest.TestCase):
    def rows(self, records, run_file="run.jsonl"):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / run_file
            path.write_text(
                "".join(json.dumps(r) + "\n" for r in records), encoding="utf-8"
            )
            with mock.patch.object(ar, "RESULTS", Path(d)):
                return ar.rows_of_run(run_file, ar.TEST_200, "A run", PLAYS, KEY)

    def test_a_repeated_call_keeps_its_last_record(self):
        rows = self.rows([record(outcome="call_error", action=None), record(time="t2")])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["outcome"], "ok")
        self.assertEqual(rows[0]["timestamp"], "t2")

    def test_scores_and_columns(self):
        (good,) = self.rows([record(action=TRY)])
        self.assertEqual(list(good), list(ar.FIELDS))
        self.assertEqual(good["win_prob_given_up_pp"], 1.5)
        self.assertEqual(good["worst_offered_pp"], 1.5)
        self.assertFalse(good["picked_best"])
        self.assertEqual(good["game_id"], "g")
        # cost_usd is absent from the record, so the cell is empty
        self.assertIsNone(good["cost_usd"])
        (bad,) = self.rows([record(outcome="not_json", action=None)])
        self.assertIsNone(bad["win_prob_given_up_pp"])
        self.assertIsNone(bad["picked_best"])

    def test_system_letters(self):
        large = next(iter(ar.s2.LARGE))
        self.assertEqual(ar.system_of(large, "none"), "E")
        self.assertEqual(ar.system_of(large, "components"), "F")
        self.assertEqual(ar.system_of("m/small", "full"), "D")
        self.assertEqual(ar.system_of("qwen/qwen3.5-9b#reasoning-off", "none"), "B")

    def test_qwen_s_openrouter_rows_get_their_own_run_name(self):
        (row,) = self.rows([record(model=ar.s2.QWEN)], run_file="trial_200.jsonl")
        self.assertEqual(row["run"], ar.RENAMED[("trial_200.jsonl", ar.s2.QWEN)])

    def test_a_play_outside_the_key_stops_the_build(self):
        r = record()
        r["case_id"] = "c99"
        with self.assertRaises(ValueError):
            self.rows([r])


class DifferencesTest(unittest.TestCase):
    def test_a_changed_cell_or_missing_row_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [
                {
                    "model_id": "m",
                    "case_id": "c01",
                    "condition": "none",
                    "seed": 1,
                    "kind": "close",
                    "outcome": "ok",
                    "chosen": FG,
                    "best": FG,
                    "win_prob_given_up_pp": 0.0,
                    "worst_offered_pp": 1.5,
                    "picked_best": True,
                }
            ]
            path = Path(d) / "scored.csv"
            fields = list(ar.SCORED)
            text = io.StringIO()
            w = csv.DictWriter(text, fieldnames=fields)
            w.writeheader()
            w.writerow({old: rows[0][new] for old, new in ar.SCORED.items()})
            path.write_text(text.getvalue(), encoding="utf-8")
            self.assertEqual(ar.differences(rows, path, lambda r: True), [])
            rows[0]["win_prob_given_up_pp"] = 0.5
            self.assertEqual(len(ar.differences(rows, path, lambda r: True)), 1)
            self.assertTrue(ar.differences(rows, path, lambda r: False))


class CommittedFilesTest(unittest.TestCase):
    """The committed run files, key files and the CSV built from them."""

    def test_every_record_file_is_read_or_named_as_left_out(self):
        found = {
            p.relative_to(ar.RESULTS).as_posix() for p in ar.RESULTS.rglob("*.jsonl")
        }
        named = (
            {f for f, _, _ in ar.RUNS}
            | set(ar.COPIED_INTO)
            | ar.NOT_REPLIES
            | ar.G_PENDING
            | ar.HEURISTICS_PENDING
        )
        self.assertLessEqual(found, named)
        # Every file named is there, except the Colab files still to come.
        self.assertEqual(
            named - found,
            {n for n in ar.HEURISTICS_PENDING if n.endswith("_qwen_colab.jsonl")}
            - found,
        )

    def test_the_left_out_files_hold_the_same_calls_as_their_copies(self):
        for old, new in ar.COPIED_INTO.items():
            copy = {ar.call_of(r): r for r in ar.st.load_latest(ar.RESULTS / new)}
            for r in ar.st.load_latest(ar.RESULTS / old):
                self.assertIn(ar.call_of(r), copy, old)
                self.assertEqual(
                    copy[ar.call_of(r)]["recommended_action"], r["recommended_action"]
                )

    def test_the_50_study_plays_have_the_same_key_entries_in_both_key_files(self):
        def cases(path):
            return {
                c["case_id"]: c
                for c in json.loads(path.read_text(encoding="utf-8"))["cases"]
            }

        old = cases(ar.STUDY / "cases" / "key.json")
        new = cases(ar.KEYS[ar.STUDY_50])
        self.assertEqual(len(old), ar.s2.STUDY_PLAYS)
        self.assertEqual({k: new[k] for k in old}, old)

    def test_the_committed_csv_and_counts_are_what_the_build_gives(self):
        rows, records = ar.build()
        ar.check(rows)
        text = io.StringIO(newline="")
        w = csv.DictWriter(text, fieldnames=ar.FIELDS)
        w.writeheader()
        w.writerows(rows)
        self.assertEqual(text.getvalue(), ar.OUT_CSV.read_bytes().decode("utf-8"))
        self.assertEqual(
            ar.report(rows, records), ar.OUT_MD.read_text(encoding="utf-8")
        )


if __name__ == "__main__":
    unittest.main()
