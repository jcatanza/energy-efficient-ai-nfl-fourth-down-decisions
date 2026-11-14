"""
Offline tests for the Gemma 4 Colab run: colab/colab_metrics.py, colab/gpu_monitor.py and
colab/make_gemma4_notebook.py. No Colab, no card and no model call.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import ast
import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
for sub in ("colab", ""):
    sys.path.insert(0, str(STUDY / sub))

import colab_metrics as cm  # noqa: E402
import gpu_monitor as gm  # noqa: E402
import run_trial as rt  # noqa: E402

try:
    import nbformat  # noqa: F401

    import make_gemma4_notebook as mg
except ImportError:  # nbformat is not a project dependency
    mg = None

COMMIT = "0123456789abcdef0123456789abcdef01234567"


def sample(t, power=None, gpu_mem=None, sys_mem=None):
    return {
        "time": t,
        "power_w": power,
        "gpu_mem_mib": gpu_mem,
        "gpu_util_pct": None,
        "sys_mem_used_mib": sys_mem,
    }


def page(
    ttft_sum,
    ttft_count,
    ttft_buckets,
    itl_sum,
    itl_count,
    name="vllm:inter_token_latency_seconds",
):
    lines = ["# HELP vllm:time_to_first_token_seconds Histogram"]
    for le, c in ttft_buckets:
        lines.append(
            f'vllm:time_to_first_token_seconds_bucket{{le="{le}",model_name="m"}} {c}'
        )
    lines += [
        f'vllm:time_to_first_token_seconds_sum{{model_name="m"}} {ttft_sum}',
        f'vllm:time_to_first_token_seconds_count{{model_name="m"}} {ttft_count}',
        f'{name}_sum{{model_name="m"}} {itl_sum}',
        f'{name}_count{{model_name="m"}} {itl_count}',
    ]
    return cm.parse_metrics("\n".join(lines))


class TestMonitorReading(unittest.TestCase):
    def test_missing_readings_become_none(self):
        self.assertIsNone(cm.number("[N/A]"))
        self.assertIsNone(cm.number(""))
        self.assertEqual(cm.number("71.5"), 71.5)

    def test_read_monitor_sorts_and_keeps_gaps(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "m.csv"
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(cm.MONITOR_FIELDS)
                w.writerow(["2.0", "", "100", "5", "900"])
                w.writerow(["1.0", "50.5", "90", "4", "800"])
            rows = cm.read_monitor(path)
        self.assertEqual([r["time"] for r in rows], [1.0, 2.0])
        self.assertIsNone(rows[1]["power_w"])
        self.assertEqual(rows[0]["sys_mem_used_mib"], 800.0)


class TestEnergyAndPeaks(unittest.TestCase):
    samples = [sample(t, 100.0, 1000 + t, 500) for t in range(0, 3601, 60)]

    def test_constant_power_for_an_hour_is_100_watt_hours(self):
        wh, covered = cm.energy(self.samples, 0, 3600)
        self.assertAlmostEqual(wh, 100.0)
        self.assertEqual(covered, 3600)

    def test_one_reading_gives_no_energy(self):
        self.assertIsNone(cm.energy(self.samples, 0, 30))

    def test_peak_looks_only_inside_the_windows(self):
        self.assertEqual(cm.peak(self.samples, [(0, 600)], "gpu_mem_mib"), 1600)
        self.assertIsNone(cm.peak(self.samples, [(10, 20)], "gpu_mem_mib"))

    def test_mean_power_skips_missing_readings(self):
        s = [sample(0, 40.0), sample(1, None), sample(2, 60.0)]
        self.assertEqual(cm.mean_power(s, 0, 2), 50.0)


class TestServerMetrics(unittest.TestCase):
    before = page(0.0, 0, [(0.1, 0), (0.5, 0), (1.0, 0), ("+Inf", 0)], 0.0, 0)
    after = page(
        20.0, 100, [(0.1, 10), (0.5, 50), (1.0, 90), ("+Inf", 100)], 50.0, 2500
    )

    def test_comment_lines_are_skipped(self):
        self.assertFalse(any(n.startswith("#") for n, _ in self.after))

    def test_histogram_change_and_quantiles(self):
        s, n, buckets = cm.histogram(self.before, self.after, cm.TTFT[0])
        self.assertEqual((s, n), (20.0, 100))
        self.assertEqual(buckets[0.5], 50)
        self.assertAlmostEqual(cm.quantile(buckets, n, 0.5), 0.5)
        self.assertAlmostEqual(cm.quantile(buckets, n, 0.9), 1.0)
        self.assertAlmostEqual(cm.quantile(buckets, n, 0.3), 0.3)

    def test_speed_gives_ttft_and_tokens_per_second(self):
        s = cm.speed(self.before, self.after)
        self.assertAlmostEqual(s["ttft_mean_s"], 0.2)
        self.assertAlmostEqual(s["tokens_per_second_after_first"], 50.0)

    def test_the_older_per_token_name_also_counts(self):
        name = "vllm:time_per_output_token_seconds"
        b = page(0.0, 0, [], 0.0, 0, name=name)
        a = page(1.0, 4, [], 10.0, 400, name=name)
        self.assertEqual(cm.speed(b, a)["per_token_source"], name)

    def test_a_restarted_server_gives_no_speed(self):
        self.assertEqual(cm.speed(self.after, self.before), {})


class TestSummarize(unittest.TestCase):
    def records(self):
        ok = {
            "outcome": "ok",
            "attempts": 1,
            "call_error": None,
            "input_tokens": 300,
            "output_tokens": 900,
            "elapsed_s": 10.0,
        }
        return [
            dict(ok),
            dict(ok, elapsed_s=20.0),
            dict(ok, outcome="not_json", attempts=2, elapsed_s=99.0),
            {
                "outcome": "call_error",
                "attempts": 7,
                "call_error": "timeout",
                "elapsed_s": 300.0,
            },
        ]

    def run_summary(self, **changes):
        samples = [sample(t, 200.0, 20000, 30000) for t in range(0, 3601, 60)]
        args = dict(
            records=self.records(),
            samples=samples,
            segments=[(0, 3600)],
            idle_w=50.0,
            session_start=-3600,
            now=3600,
            cu_per_hour=5.0,
            usd_per_cu=0.1,
            before=TestServerMetrics.before,
            after=TestServerMetrics.after,
            reasoning_counts=[400, 600],
            runtime={"card": "A100"},
        )
        args.update(changes)
        return cm.summarize(**args)

    def test_every_figure_of_the_rule(self):
        s = self.run_summary()
        self.assertEqual((s["calls"], s["valid_replies"]), (4, 2))
        self.assertEqual(s["latency_first_attempt_calls"], 2)
        self.assertEqual(s["latency_median_s"], 15.0)
        self.assertEqual(s["output_tokens_total"], 2700)
        self.assertAlmostEqual(s["energy_wh"], 200.0)
        self.assertAlmostEqual(s["energy_above_idle_wh"], 150.0)
        self.assertAlmostEqual(s["mean_power_during_run_w"], 200.0)
        self.assertEqual(s["compute_units"], 10.0)
        self.assertAlmostEqual(s["cost_usd"], 1.0)
        self.assertAlmostEqual(s["cost_usd_per_valid_decision"], 0.5)
        self.assertAlmostEqual(s["energy_wh_per_valid_decision"], 100.0)
        self.assertEqual(s["reasoning_tokens_per_valid_reply"], 500)
        self.assertEqual(s["peak_gpu_memory_mib"], 20000)
        self.assertEqual(s["inference_time_s"], 3600)
        self.assertEqual(s["runtime"], {"card": "A100"})

    def test_a_run_from_an_earlier_runtime_is_flagged_in_the_cost(self):
        s = self.run_summary(session_start=1800)
        self.assertEqual(s["session_hours"], 0.5)
        self.assertTrue(any("earlier runtimes" in x for x in s["not_recorded"]))
        self.assertFalse(
            any("earlier runtimes" in x for x in self.run_summary()["not_recorded"])
        )

    def test_what_is_missing_is_named(self):
        s = self.run_summary(
            cu_per_hour=0.0, idle_w=None, samples=[], before={}, after={}
        )
        for item in (
            "inference cost",
            "energy",
            "energy above idle",
            "card memory",
            "time to first token",
            "tokens per second",
        ):
            self.assertIn(item, s["not_recorded"])
        self.assertIsNone(s["cost_usd_per_valid_decision"])


class TestGpuMonitor(unittest.TestCase):
    def test_card_reading_parses_and_blanks_unavailable_values(self):
        def run(cmd, **kw):
            return SimpleNamespace(stdout="[N/A], 2048, 87\n")

        self.assertEqual(gm.card_reading(run), ("", "2048", "87"))

    def test_no_card_gives_blank_readings(self):
        self.assertEqual(
            gm.card_reading(lambda cmd, **kw: SimpleNamespace(stdout="")), ("", "", "")
        )

    def test_a_runtime_without_nvidia_smi_gives_blank_readings(self):
        def run(cmd, **kw):
            raise FileNotFoundError("nvidia-smi")

        self.assertEqual(gm.card_reading(run), ("", "", ""))

    def test_system_memory_is_total_minus_available(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "meminfo"
            p.write_text(
                "MemTotal:  4194304 kB\nMemFree: 1 kB\nMemAvailable:  1048576 kB\n"
            )
            self.assertEqual(gm.system_memory_used_mib(p), "3072")
            self.assertEqual(gm.system_memory_used_mib(Path(d) / "missing"), "")

    def test_the_columns_match_the_reader(self):
        self.assertEqual(gm.FIELDS, cm.MONITOR_FIELDS)


@unittest.skipIf(mg is None, "nbformat is not installed")
class TestGemma4Notebook(unittest.TestCase):
    def setUp(self):
        self.nb = mg.build(COMMIT)
        self.code = [c.source for c in self.nb.cells if c.cell_type == "code"]

    def cell(self, title):
        return next(c for c in self.code if title in c.splitlines()[0])

    def test_every_code_cell_is_valid_python(self):
        for src in self.code:
            ast.parse(src)

    def test_steps_are_numbered_in_order(self):
        numbers = [int(c.splitlines()[0].split()[1].rstrip(".")) for c in self.code]
        self.assertEqual(numbers, list(range(1, 9)))

    def test_settings_pin_the_commit_and_a_reasoning_model(self):
        settings = self.code[0]
        self.assertIn(f'REPO_COMMIT = "{COMMIT}"', settings)
        self.assertIn(f'BUNDLE_FILE = "thea_{COMMIT[:7]}.bundle"', settings)
        self.assertIn(mg.MODEL_ID, {m for m, _ in rt.REASONING_MODELS})
        for repo, _ in mg.WEIGHTS.values():
            self.assertIn(repo, settings)

    def test_results_go_to_their_own_folder(self):
        fetch = self.code[1]
        self.assertIn("nfl_gemma4", fetch)
        self.assertNotIn("nfl_qwen", fetch)

    def test_the_server_splits_the_thinking_and_ignores_download_defaults(self):
        server = self.cell("4.")
        self.assertIn('"--reasoning-parser", "gemma4"', server)
        self.assertIn('"--generation-config", "vllm"', server)
        self.assertIn('"--chat-template", TEMPLATE', server)

    def test_preflight_comes_before_the_idle_reading(self):
        self.assertIn("Preflight", self.code[4].splitlines()[0])
        self.assertIn("idle power", self.code[5].splitlines()[0])

    def test_the_run_uses_the_local_server_resumes_and_has_a_pilot(self):
        run = self.cell("7.")
        self.assertIn('"--server", SERVER_URL', run)
        self.assertIn('"--resume"', run)
        self.assertIn('"--seeds", "1"', run)

    def test_the_summary_calls_the_metrics_module(self):
        self.assertIn("cm.summarize(", self.cell("8."))

    def test_the_same_commit_builds_the_same_notebook(self):
        self.assertEqual(
            nbformat.writes(mg.build(COMMIT)), nbformat.writes(mg.build(COMMIT))
        )

    def test_the_committed_notebook_matches_the_builder(self):
        committed = (STUDY / "colab" / "nfl_gemma4_colab.ipynb").read_text(
            encoding="utf-8"
        )
        commit = next(
            line.split('"')[1]
            for line in nbformat.reads(committed, as_version=4)
            .cells[1]
            .source.splitlines()
            if line.startswith("REPO_COMMIT")
        )
        self.assertEqual(nbformat.writes(mg.build(commit)) + "\n", committed)

    def test_the_summary_stops_the_monitor_after_reading_it(self):
        summary = self.cell("8.")
        self.assertLess(
            summary.index("cm.summarize("),
            summary.index("open(STOP_FILE"),
        )

    def test_the_run_refuses_to_start_without_the_monitor(self):
        run = self.cell("7.")
        self.assertIn("monitor.poll() is not None", run)
        self.assertLess(run.index("raise RuntimeError"), run.index("subprocess.Popen"))


class TestScoreGemma4Colab(unittest.TestCase):
    """The scorer of the full run, on the files committed in results/colab_gemma4/."""

    @classmethod
    def setUpClass(cls):
        import score_gemma4_colab as sg

        cls.sg = sg
        cls.info, cls.summary, cls.recs = sg.rebuild()

    def test_the_saved_files_rebuild_the_notebook_summary(self):
        self.assertEqual(self.summary["valid_replies"], 1800)
        self.assertAlmostEqual(self.summary["energy_wh"], self.info["energy_wh"])

    def test_a_changed_figure_stops_the_scorer(self):
        changed = dict(self.summary, energy_wh=self.summary["energy_wh"] + 1)
        with self.assertRaises(ValueError):
            self.sg.check_reproduced(self.info, changed)

    def test_a_figure_missing_on_one_side_only_stops_the_scorer(self):
        self.assertTrue(self.sg.differs(None, 1.0))
        self.assertFalse(self.sg.differs(None, None))
        missing = dict(self.summary, ttft_mean_s=None)
        with self.assertRaises(ValueError):
            self.sg.check_reproduced(self.info, missing)

    def test_the_rate_in_step_1_is_recovered(self):
        self.assertAlmostEqual(self.sg.rate_used(self.info), 16.73, places=6)
        self.assertAlmostEqual(self.sg.cost_per_unit(self.info), 0.10, places=9)

    def test_same_choice_pairs_valid_replies_by_play_and_seed(self):
        a = [
            {"case_id": "p1", "seed": 1, "chosen": "punt", "outcome": "ok"},
            {"case_id": "p1", "seed": 2, "chosen": "punt", "outcome": "ok"},
            {"case_id": "p2", "seed": 1, "chosen": None, "outcome": "not_json"},
        ]
        b = [
            {"case_id": "p1", "seed": 1, "chosen": "punt", "outcome": "ok"},
            {"case_id": "p1", "seed": 2, "chosen": "field_goal", "outcome": "ok"},
            {"case_id": "p2", "seed": 1, "chosen": "punt", "outcome": "ok"},
        ]
        self.assertEqual(self.sg.same_choice(a, b), (1, 2))

    @unittest.skipIf(mg is None, "nbformat is not installed")
    def test_a_short_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            mg.build("abc1234")


if __name__ == "__main__":
    unittest.main()
