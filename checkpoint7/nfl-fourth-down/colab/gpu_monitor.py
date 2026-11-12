"""
gpu_monitor.py

Samples the graphics card and the system memory once a second and appends each sample to a CSV
file, until the stop file appears. The Colab notebook starts it in the background before it
measures idle power, and colab_metrics.py reads the file afterwards.

    python gpu_monitor.py OUT.csv STOP_FILE [--interval 1.0]

Columns: time (Unix seconds), power_w, gpu_mem_mib, gpu_util_pct, sys_mem_used_mib. A reading the
card does not give is left empty.
"""

import argparse
import csv
import os
import subprocess
import time

QUERY = "power.draw,memory.used,utilization.gpu"
FIELDS = ("time", "power_w", "gpu_mem_mib", "gpu_util_pct", "sys_mem_used_mib")


def card_reading(run=subprocess.run):
    """(power in watts, memory used in MiB, utilization in %) of the first card, as text.
    All three are empty when the runtime has no nvidia-smi, as on a CPU or TPU runtime."""
    try:
        done = run(
            ["nvidia-smi", f"--query-gpu={QUERY}", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
        )
    except OSError:
        return ("", "", "")
    first = done.stdout.strip().splitlines()[0] if done.stdout.strip() else ""
    cells = [c.strip() for c in first.split(",")]
    cells += [""] * (3 - len(cells))
    return tuple("" if c.startswith("[") else c for c in cells[:3])


def system_memory_used_mib(meminfo="/proc/meminfo"):
    """MemTotal minus MemAvailable, in MiB; empty text when /proc/meminfo is missing."""
    try:
        values = {}
        with open(meminfo, encoding="utf-8") as f:
            for line in f:
                key, rest = line.split(":", 1)
                values[key] = int(rest.split()[0])
        return f"{(values['MemTotal'] - values['MemAvailable']) / 1024:.0f}"
    except (OSError, KeyError, ValueError):
        return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[3])
    ap.add_argument("out")
    ap.add_argument("stop_file")
    ap.add_argument("--interval", type=float, default=1.0)
    args = ap.parse_args()
    new = not os.path.exists(args.out)
    with open(args.out, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(FIELDS)
        while not os.path.exists(args.stop_file):
            w.writerow(
                [f"{time.time():.3f}", *card_reading(), system_memory_used_mib()]
            )
            f.flush()
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
