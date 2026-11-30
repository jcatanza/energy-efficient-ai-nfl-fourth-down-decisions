"""
Offline tests for checkpoint7/nfl-fourth-down/energy/estimate_energy.py: the EcoLogits estimates
of energy and carbon for the replies behind the paper's figures.

They work the formula out a second time from its constants, check which end of each range takes
which assumption, and check that the committed page and CSV file hold what the script computes.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "energy"))

import save_host_list  # noqa: E402  (standard library only)

try:
    import ecologits  # noqa: F401
    import numpy  # noqa: F401

    HAVE = True
except ImportError:
    HAVE = False

if HAVE:
    import estimate_energy as ee


def by_hand(active, gpus, tokens, elapsed, pue):
    """EcoLogits 0.12.0's request energy in Wh, written out from its published constants."""
    cards = (
        gpus
        * tokens
        * (
            1.1665273170451914e-06 * math.exp(-0.011205921025579175 * 64) * active
            + 4.052928146734005e-05
        )
    )
    own_latency = tokens * (
        0.0006785088094353663 * active
        + 0.0003119310311688259 * 64
        + 0.019473717579473387
    )
    seconds = min(elapsed, own_latency)
    server = seconds / 3600 * 1200 * (gpus / 8) / 64
    return pue * (cards + server)


def reply(tokens, elapsed):
    return {
        "model_id": "m",
        "case_id": "c",
        "output_tokens": tokens,
        "elapsed_s": elapsed,
    }


@unittest.skipUnless(HAVE, "ecologits and numpy are needed")
class TestFormula(unittest.TestCase):
    def test_the_version_is_the_one_the_page_names(self):
        self.assertEqual(ecologits.__version__, ee.ECOLOGITS_VERSION)

    def test_a_small_model_on_one_card(self):
        for elapsed in (1000.0, 0.5):  # EcoLogits' own latency, then the measured one
            energy, carbon = ee.impacts(7.6, 7.6, 100, elapsed, 1.09)
            self.assertAlmostEqual(
                energy, by_hand(7.6, 1, 100, elapsed, 1.09), places=12
            )
            self.assertAlmostEqual(carbon, energy * 0.3844, places=12)

    def test_a_large_model_on_thirty_two_cards(self):
        energy, _ = ee.impacts(70, 670, 300, 1000.0, 1.20)
        self.assertAlmostEqual(energy, by_hand(70, 32, 300, 1000.0, 1.20), places=10)

    def test_the_cards_alone_leave_out_the_server_and_the_overhead(self):
        spec = {"total": 7.6, "active_low": 7.6}
        got = ee.card_only_wh(spec, [reply(100, 1.0)] * 2)
        both = 2 * by_hand(7.6, 1, 100, 0.0, 1.0)  # no seconds, so no server energy
        self.assertAlmostEqual(got, both, places=12)

    def test_each_end_of_the_range_takes_both_low_or_both_high_values(self):
        spec = {
            "total": 670,
            "active_low": 70,
            "active_high": 200,
            "tps": None,
            "ttft": None,
        }
        low, high, c_low, c_high = ee.bounds(spec, [reply(300, 1000.0)])
        self.assertAlmostEqual(low, by_hand(70, 32, 300, 1000.0, 1.09), places=10)
        self.assertAlmostEqual(high, by_hand(200, 32, 300, 1000.0, 1.20), places=10)
        self.assertLess(c_low, c_high)

    def test_a_reply_without_tokens_stops_the_estimate(self):
        spec = {
            "total": 7.6,
            "active_low": 7.6,
            "active_high": 7.6,
            "tps": None,
            "ttft": None,
        }
        with self.assertRaises(ValueError):
            ee.bounds(spec, [reply(None, 1.0)])

    def test_model_counts_come_from_the_stated_source(self):
        listed = ee.model_spec("anthropic/claude-opus-5.5")
        self.assertEqual(
            (listed["total"], listed["active_low"], listed["active_high"]),
            (670, 70, 200),
        )
        facts = ee.model_spec("qwen/qwen3.5-9b#reasoning-off")
        self.assertEqual(facts["source"], "the study's model facts")
        self.assertAlmostEqual(facts["active_high"], 9.653104368)

    def test_numbers_keep_three_digits(self):
        self.assertEqual(ee.span(6.0951, 6.7166), "6.1 to 6.72")
        self.assertEqual(ee.span(1152.4, 2281.0), "1,150 to 2,280")


class TestHostList(unittest.TestCase):
    def test_a_list_without_a_study_host_is_refused(self):
        with self.assertRaisesRegex(ValueError, "DekaLLM"):
            save_host_list.rows(
                [{"name": h} for h in save_host_list.HOSTS if h != "DekaLLM"]
            )

    def test_a_host_with_no_listed_place_says_so(self):
        found = save_host_list.rows([{"name": h} for h in save_host_list.HOSTS])
        self.assertEqual(found[0]["headquarters"], "not listed")
        self.assertEqual(len(found), len(save_host_list.HOSTS))


@unittest.skipUnless(HAVE, "ecologits and numpy are needed")
class TestRecords(unittest.TestCase):
    def test_a_reply_after_a_failed_record_in_its_file_counts_as_sent_again(self):
        def line(case, outcome, stamp):
            return {
                "model_id": "m",
                "case_id": case,
                "condition": "none",
                "seed": 1,
                "timestamp": stamp,
                "outcome": outcome,
            }

        failed, again = line("a", "call_error", "t1"), line("a", "ok", "t2")
        first_time, elsewhere = line("b", "ok", "t3"), line("c", "ok", "t4")
        with tempfile.TemporaryDirectory() as folder:
            one = Path(folder) / "one.jsonl"
            one.write_text(
                "".join(json.dumps(r) + "\n" for r in (failed, again, first_time))
            )
            # A failure in another file is not an earlier round of this call.
            two = Path(folder) / "two.jsonl"
            two.write_text(json.dumps(line("c", "call_error", "t0")) + "\n")
            three = Path(folder) / "u.jsonl"
            three.write_text(json.dumps(elsewhere) + "\n")
            found = ee.resent_replies([again, first_time, elsewhere], Path(folder))
        self.assertEqual(found, {ee.identity(again)})

    def test_a_power_log_that_misses_the_calls_stops_with_the_reason(self):
        other = dict(ee.SESSIONS[0], monitor=ee.SESSIONS[1]["monitor"])
        with mock.patch.object(ee, "SESSIONS", (other,)):
            with self.assertRaisesRegex(ValueError, "no measured energy"):
                ee.measured_rows()

    def test_the_size_differences_include_ministral(self):
        found = dict(ee.size_differences())
        total_used, total_recorded = found[ee.MINISTRAL][0]
        self.assertAlmostEqual(total_used, 8.02, places=2)
        self.assertAlmostEqual(total_recorded, 8.918, places=3)


@unittest.skipUnless(HAVE, "ecologits and numpy are needed")
class TestCommittedResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = ee.results()

    def test_the_replies_are_the_ones_behind_the_54_figures(self):
        self.assertEqual(len(self.result["raw"]), 54)
        self.assertEqual(self.result["replies"], 116_400)

    def test_the_page_is_the_one_the_script_writes(self):
        self.assertEqual(ee.OUT_MD.read_text(encoding="utf-8"), ee.page(self.result))

    def test_the_csv_file_holds_every_model_and_condition(self):
        with ee.OUT_CSV.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 54)
        for saved, row in zip(rows, self.result["rows"]):
            self.assertEqual(saved["model_id"], row["model_id"])
            self.assertEqual(saved["wh_per_1000_low"], f"{row['wh_per_1000_low']:.6g}")
            self.assertEqual(
                saved["gco2e_per_1000_high"], f"{row['gco2e_per_1000_high']:.6g}"
            )

    def test_the_replies_that_needed_more_than_one_attempt_are_all_counted(self):
        self.assertEqual(self.result["retried"], 1_233)
        self.assertEqual(self.result["resent_only"], 6_686)
        self.assertIn(
            "7,919 replies needed more than one attempt", ee.page(self.result)
        )

    def test_the_saved_host_list_covers_every_host_and_matches_the_wording(self):
        listed = {h["host"]: h["headquarters"] for h in ee.hosts_listed()}
        served = {}
        for (model, _), replies in self.result["raw"].items():
            for r in replies:
                if r.get("provider"):
                    served.setdefault(r["provider"], set()).add(model)
        self.assertLessEqual(set(served), set(listed))
        abroad = set().union(*(m for h, m in served.items() if listed[h] != "US"))
        self.assertEqual(
            abroad,
            {
                "mistralai/ministral-8b-2512",
                "nvidia/nemotron-3-nano-30b-a3b",
                "openai/gpt-oss-20b",
            },
        )

    def test_the_measured_runs_are_the_three_behind_the_paper(self):
        runs = self.result["measured"]
        self.assertEqual([r["calls"] for r in runs], [2256, 4512, 238])


if __name__ == "__main__":
    unittest.main()
