"""
Offline tests for checkpoint7/nfl-fourth-down/colab/compare_servers.py and
checkpoint7/nfl-fourth-down/judge/weaker_judge.py, and for the committed files they read.
No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "colab"))
sys.path.insert(0, str(STUDY / "judge"))

import compare_servers as cs  # noqa: E402
import judge_reasons as jr  # noqa: E402
import weaker_judge as wj  # noqa: E402


class TestCompareServers(unittest.TestCase):
    def test_run_pairs_takes_every_two_runs_of_a_play(self):
        rows = {
            ("c01", "none", s): {"chosen": a}
            for s, a in ((1, "punt"), (2, "punt"), (3, "field_goal"))
        }
        pairs = list(cs.run_pairs(list(rows), rows))
        self.assertEqual(len(pairs), 3)
        self.assertEqual(cs.same_share(pairs), (1, 3))

    def test_run_pairs_skips_a_play_with_one_run(self):
        rows = {("c01", "none", 1): {"chosen": "punt"}}
        self.assertEqual(list(cs.run_pairs(list(rows), rows)), [])

    def test_uses_the_shared_table_helpers_not_copies(self):
        for name in ("f2", "rng", "excludes_zero", "games_of"):
            self.assertFalse(
                hasattr(cs, name), f"compare_servers has its own copy of {name}"
            )

    def test_colab_file_matches_the_200_play_prompts(self):
        cases = {
            c["case_id"]: c
            for c in json.loads((STUDY / "cases_200" / "cases.json").read_text())[
                "cases"
            ]
        }
        recs = [
            json.loads(line)
            for line in cs.COLAB.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(recs), 1800)
        self.assertEqual(
            len({(r["case_id"], r["condition"], r["seed"]) for r in recs}), 1800
        )
        for r in recs:
            self.assertEqual(r["model_id"], cs.MODEL)
            prompt = cases[r["case_id"]]["prompts"][r["condition"]]
            self.assertEqual(
                hashlib.sha256(prompt.encode()).hexdigest(), r["prompt_sha256"]
            )
            self.assertEqual(r["decoding_params"]["temperature"], 0.7)


class TestWeakerJudge(unittest.TestCase):
    def test_the_payload_names_the_model_and_hosts_it_is_given(self):
        job = {"prompt": "p", "judge_run": 1}
        default = jr.build_payload(job)
        self.assertEqual(default["model"], jr.JUDGE_MODEL)
        self.assertEqual(default["provider"]["order"], list(jr.JUDGE_PIN))
        weak = jr.build_payload(job, wj.WEAK_MODEL, wj.WEAK_PIN)
        self.assertEqual(weak["model"], "openai/gpt-oss-20b")
        self.assertEqual(weak["provider"]["order"], list(wj.WEAK_PIN))
        self.assertEqual(weak["temperature"], default["temperature"])

    def test_the_sheets_rebuild_and_pair_with_their_labels(self):
        first, second, rows_large = wj.sheets()
        self.assertEqual((len(first), len(second)), (50, 50))
        jobs = wj.plan_jobs(first, second)
        self.assertEqual(len(jobs), 200)
        for sample, path, prefix in (
            (first, jr.SHEET, "L"),
            (second, jr.SHEET2, "M"),
        ):
            wj.sj.label_check(
                sample,
                wj.sj.read_labels(path),
                rows_large,
                prefix,
                wj.sj.read_reasons(path),
            )

    def test_saved_records_come_from_the_smaller_judge(self):
        recs = list(jr.latest_judgements(wj.OUTPUT).values())
        self.assertEqual(len(recs), 200)
        self.assertTrue(all(r["judge_model"] == wj.WEAK_MODEL for r in recs))
        self.assertTrue(all(r["outcome"] == "ok" for r in recs))


if __name__ == "__main__":
    unittest.main()
