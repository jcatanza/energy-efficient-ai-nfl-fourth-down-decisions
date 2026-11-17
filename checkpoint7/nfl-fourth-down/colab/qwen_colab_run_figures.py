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
"""

import argparse
import statistics
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import colab_metrics as cm  # noqa: E402
import score_trial as st  # noqa: E402

IDLE_S = 60  # the notebook's run step waits this long before the first call
NOT_RECORDED = "not recorded"


def records(paths):
    """One record per call: the last one written, as the scorers read them."""
    return [r for path in paths for r in st.load_latest(path)]


def mean_of(recs, field):
    vals = [r[field] for r in recs if r.get(field) is not None]
    return statistics.fmean(vals) if vals else NOT_RECORDED


def figures(monitor, record_paths):
    samples = cm.read_monitor(monitor)
    recs = records(record_paths)
    starts = [datetime.fromisoformat(r["timestamp"]).timestamp() for r in recs]
    ends = [s + (r.get("elapsed_s") or 0) for s, r in zip(starts, recs)]
    first, last = min(starts), max(ends)
    valid = sum(r["outcome"] == "ok" for r in recs)
    out = {
        "calls": len(recs),
        "valid replies": valid,
        "seconds of calls": last - first,
    }
    # Energy needs readings both before the calls (idle) and during them.
    idle = cm.mean_power(samples, samples[0]["time"], samples[0]["time"] + IDLE_S)
    during = cm.energy(samples, first, last)
    if idle is None or during is None:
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
        value = cm.peak(samples, [(first, last)], field)
        out[name] = NOT_RECORDED if value is None else value
    answered = [r for r in recs if r["outcome"] != "call_error"]
    out["tokens in per call"] = mean_of(answered, "input_tokens")
    out["tokens out per call"] = mean_of(answered, "output_tokens")
    latencies = [r["elapsed_s"] for r in answered if r.get("elapsed_s") is not None]
    out["median latency per call (s)"] = (
        statistics.median(latencies) if latencies else NOT_RECORDED
    )
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[2])
    ap.add_argument("monitor", help="the card monitor's CSV file")
    ap.add_argument("records", nargs="+", help="the runner's record files")
    args = ap.parse_args(argv)
    for name, value in figures(args.monitor, args.records).items():
        if isinstance(value, float):
            value = f"{value:,.2f}"
        elif isinstance(value, int):
            value = f"{value:,}"
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
