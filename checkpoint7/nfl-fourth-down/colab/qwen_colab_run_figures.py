"""
qwen_colab_run_figures.py

The Colab rule's figures (study log, Terms) for one run of the notebook that
make_qwen_notebook.py builds, from what that run leaves behind: the runner's records and the
card monitor's samples (gpu_monitor.py). That notebook takes no snapshot of the vLLM server's
metrics page, so the time to the first token and the time per output token are not recorded.
Qwen 2.5 7B writes no reasoning text, so it has no reasoning tokens. The compute units come from
Colab's resources panel, read by the person who ran the notebook.

The calls run from the earliest record's timestamp, set just before its call is sent, to the
latest timestamp plus that call's elapsed time. The idle power is the mean over the monitor's
first 60 seconds, which the notebook's run step leaves before the first call. The energy above
idle is the energy over the calls less the idle power over the same time.

    python colab/qwen_colab_run_figures.py results/monitor_g_every_order_qwen_colab.csv \\
        results/trial_g_*_qwen_colab.jsonl

When CodeCarbon ran, --codecarbon adds its figures and the monitor's card energy over the same
seconds (study log entry 59):

    python colab/qwen_colab_run_figures.py results/monitor_heuristics_every_order_qwen_colab.csv \\
        results/trial_heuristics_*_qwen_colab.jsonl \\
        --codecarbon results/codecarbon_heuristics_every_order_qwen_colab.csv

A restarted run's monitor covers only the calls after the restart, so energy and memory are
"not recorded" whenever the monitor's samples do not span every call counted. --since counts
only the calls sent at or after a UTC time, such as the restarted runtime's start in the session
file. Qwen3.5-9B's heuristics run on Colab restarted once (study log entry 65):

    python colab/qwen_colab_run_figures.py \\
        results/monitor_qwen35_reasoning_heuristics_every_order.csv \\
        results/trial_heuristics_*_qwen35_reasoning_colab.jsonl \\
        --since 2026-11-22T05:57:12+00:00 \\
        --codecarbon results/codecarbon_qwen35_reasoning_heuristics_every_order.csv
"""

import argparse
import csv
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import colab_metrics as cm  # noqa: E402
import score_trial as st  # noqa: E402

IDLE_S = 60  # the notebook's run step waits this long before the first call
# The monitor samples about once a second and stops as the last call ends, so its last sample
# can fall a fraction of a second before that end (0.35 s in Qwen 2.5 7B's heuristics run).
END_SLACK_S = 2
NOT_RECORDED = "not recorded"


def records(paths):
    """One record per call: the last one written, as the scorers read them."""
    return [r for path in paths for r in st.load_latest(path)]


def mean_of(recs, field):
    vals = [r[field] for r in recs if r.get(field) is not None]
    return statistics.fmean(vals) if vals else NOT_RECORDED


def figures(monitor, record_paths, since=None):
    """The run's figures. since, a UTC time as seconds, keeps only the calls sent at or after it."""
    samples = cm.read_monitor(monitor)
    recs = records(record_paths)
    if since is not None:
        recs = [r for r in recs if datetime.fromisoformat(r["timestamp"]).timestamp() >= since]
        if not recs:
            raise ValueError("no call was sent at or after the --since time")
    starts = [datetime.fromisoformat(r["timestamp"]).timestamp() for r in recs]
    ends = [s + (r.get("elapsed_s") or 0) for s, r in zip(starts, recs)]
    first, last = min(starts), max(ends)
    valid = sum(r["outcome"] == "ok" for r in recs)
    out = {
        "calls": len(recs),
        "valid replies": valid,
        "seconds of calls": last - first,
    }
    # Energy needs readings both before the calls (idle) and during all of them. A monitor that
    # starts after the first call, as in a restarted run, covers only part of the calls.
    # The idle window, the monitor's first 60 seconds, must also end before the first call.
    covered = (
        bool(samples)
        and samples[0]["time"] + IDLE_S <= first
        and samples[-1]["time"] >= last - END_SLACK_S
    )
    idle = (
        cm.mean_power(samples, samples[0]["time"], samples[0]["time"] + IDLE_S)
        if samples
        else None
    )
    during = cm.energy(samples, first, last)
    if not covered or idle is None or during is None:
        out["energy"] = NOT_RECORDED
    else:
        watt_hours, seconds = during
        above = watt_hours - idle * seconds / 3600
        out.update(
            {
                "idle power (W)": idle,
                "mean power during calls (W)": cm.mean_power(samples, first, last),
                "energy during calls (Wh)": watt_hours,
                "energy above idle (Wh)": above,
                "energy above idle per valid reply (J)": (
                    above * 3600 / valid if valid else NOT_RECORDED
                ),
            }
        )
    for name, field in (
        ("peak card memory (MiB)", "gpu_mem_mib"),
        ("peak system memory (MiB)", "sys_mem_used_mib"),
    ):
        value = cm.peak(samples, [(first, last)], field) if covered else None
        out[name] = NOT_RECORDED if value is None else value
    answered = [r for r in recs if r["outcome"] != "call_error"]
    out["tokens in per call"] = mean_of(answered, "input_tokens")
    out["tokens out per call"] = mean_of(answered, "output_tokens")
    latencies = [r["elapsed_s"] for r in answered if r.get("elapsed_s") is not None]
    out["median latency per call (s)"] = (
        statistics.median(latencies) if latencies else NOT_RECORDED
    )
    return out


def codecarbon_check(monitor, codecarbon_csv):
    """CodeCarbon's figures beside the monitor's card energy over CodeCarbon's own window.

    CodeCarbon writes one row when its tracker stops: the stop time, the seconds it ran, and
    each part's energy in kWh. It reads the card's energy from the card's own counter, as the
    monitor does, but estimates the processor's and the memory's when it does not know the
    processor; its log says which. Colab keeps its clock in UTC, so a stop time with no offset
    is read as UTC; in the heuristics run it falls one second after the last call ends. The
    stop time is in whole seconds, so the window can sit up to a second off CodeCarbon's own.
    The monitor's seconds show how much of the window its samples cover.
    """
    with open(codecarbon_csv, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if len(rows) != 1:
        raise ValueError(f"{codecarbon_csv}: expected one row, found {len(rows)}")
    row = rows[0]
    seconds = float(row["duration"])
    stop = datetime.fromisoformat(row["timestamp"])
    if stop.tzinfo is None:
        stop = stop.replace(tzinfo=timezone.utc)
    end = stop.timestamp()
    monitor_part = cm.energy(cm.read_monitor(monitor), end - seconds, end)
    return {
        "CodeCarbon seconds": seconds,
        "CodeCarbon card energy (Wh)": float(row["gpu_energy"]) * 1000,
        "monitor card energy over the same seconds (Wh)": (
            NOT_RECORDED if monitor_part is None else monitor_part[0]
        ),
        "monitor seconds in that window": (
            NOT_RECORDED if monitor_part is None else monitor_part[1]
        ),
        "CodeCarbon processor energy (Wh)": float(row["cpu_energy"]) * 1000,
        "CodeCarbon memory energy (Wh)": float(row["ram_energy"]) * 1000,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[2])
    ap.add_argument("monitor", help="the card monitor's CSV file")
    ap.add_argument("records", nargs="+", help="the runner's record files")
    ap.add_argument(
        "--codecarbon", metavar="CSV", help="also compare CodeCarbon's figures, if it ran"
    )
    ap.add_argument(
        "--since",
        metavar="UTC",
        help="count only the calls sent at or after this time, such as 2026-11-22T05:57:12+00:00",
    )
    args = ap.parse_args(argv)
    since = None
    if args.since:
        when = datetime.fromisoformat(args.since)
        if when.tzinfo is None:
            raise SystemExit("--since needs a time zone, such as +00:00")
        since = when.timestamp()
    found = figures(args.monitor, args.records, since)
    if args.codecarbon:
        found.update(codecarbon_check(args.monitor, args.codecarbon))
    for name, value in found.items():
        if isinstance(value, float):
            value = f"{value:,.2f}"
        elif isinstance(value, int):
            value = f"{value:,}"
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
