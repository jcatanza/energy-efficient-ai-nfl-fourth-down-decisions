"""Time nfl4th, the reference model, and write results/nfl4th_time.json and .md.

Systems A, C and D all need nfl4th's numbers before a decision, so its own time and cost
belong to those systems. This script runs nfl4th 1.0.7 (through costs/time_nfl4th.R) on two
sets of 2026 fourth downs: the 50 plays of the study, and every fourth down of the season.
For each set it times loading the package once and then 3 calls in one session. The first call
also downloads the schedule from the nflverse site; the later calls are computing alone.

nfl4th runs on this computer, so its cost is the computer's time: no fee is charged per call.
The processor, its core count and the memory are recorded with the times.

Needs R 4.3.3 with nfl4th 1.0.7 in ~/R/library, an internet connection, and
NFL_DATA pointing at the folder that holds nfl4th/pbp_all/play_by_play_2026.parquet.

    NFL_DATA=~/data/thea-nfl python costs/time_nfl4th.py
"""

import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
R_SCRIPT = HERE / "time_nfl4th.R"
KEY = STUDY / "cases" / "key.json"
OUT_JSON = STUDY / "results" / "nfl4th_time.json"
OUT_MD = STUDY / "results" / "nfl4th_time.md"
REPEATS = 3
SEASON = 2026


def machine():
    """The processor, its logical core count and the memory, as this computer reports them."""
    info = {"system": platform.platform(), "logical_cores": os.cpu_count()}
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                info["processor"] = line.split(":", 1)[1].strip()
                break
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal"):
                info["memory_gb"] = round(int(line.split()[1]) / 1024**2, 1)
                break
    except OSError:
        pass
    return info


def study_plays(key_path=KEY):
    """(game_id, play_id) of the 50 plays."""
    cases = json.loads(Path(key_path).read_text(encoding="utf-8"))["cases"]
    return {(c["game_id"], int(c["play_id"])) for c in cases}


def per_play(times):
    """Seconds per play for the computing calls (all but the first), and the first call."""
    calls = times["call_seconds"]
    later = calls[1:] or calls
    mean_later = sum(later) / len(later)
    return {
        "first_call_seconds": calls[0],
        "later_call_seconds": mean_later,
        "seconds_per_play": mean_later / times["plays"],
    }


def run_r(plays_frame):
    with tempfile.TemporaryDirectory(prefix="nfl4th_time_") as work:
        src, out = Path(work) / "plays.csv", Path(work) / "times.json"
        plays_frame.to_csv(src, index=False)
        done = subprocess.run(
            ["Rscript", str(R_SCRIPT), str(src), str(out), str(REPEATS)],
            capture_output=True,
            text=True,
        )
        if done.returncode != 0:
            sys.exit(f"Rscript failed:\n{done.stdout}\n{done.stderr}")
        return json.loads(out.read_text())


def report(results, info):
    lines = [
        "# Time and cost of nfl4th",
        "",
        f"nfl4th {results['study']['nfl4th_version']} on {results['study']['r_version']}, on "
        f"{info.get('processor', 'an unknown processor')} with {info['logical_cores']} logical "
        f"cores and {info.get('memory_gb', '?')} GB of memory. It runs on this computer, so it "
        "has no fee per call. The first call in a session also downloads the schedule from the "
        "nflverse site; the later calls are computing alone.",
        "",
        "| Plays | Loading the package (seconds) | First call (seconds) "
        "| Later calls, average (seconds) | Seconds per play, later calls |",
        "|---|---|---|---|---|",
    ]
    for name, t in results.items():
        p = per_play(t)
        lines.append(
            f"| {name} ({t['plays']}) | {t['load_seconds']:.1f} "
            f"| {p['first_call_seconds']:.1f} | {p['later_call_seconds']:.1f} "
            f"| {p['seconds_per_play']:.4f} |"
        )
    return "\n".join(lines) + "\n"


def main():
    import pandas as pd

    nfl_data = os.environ.get("NFL_DATA")
    if not nfl_data:
        sys.exit("set NFL_DATA to the folder that holds nfl4th/pbp_all")
    parquet = Path(nfl_data) / "nfl4th" / "pbp_all" / f"play_by_play_{SEASON}.parquet"
    fourth = pd.read_parquet(parquet).query("down == 4")
    wanted = study_plays()
    mask = [(g, int(p)) in wanted for g, p in zip(fourth.game_id, fourth.play_id)]
    study = fourth[mask]
    if len(study) != len(wanted):
        sys.exit(f"found {len(study)} of the {len(wanted)} study plays")
    results = {"study": run_r(study), "season": run_r(fourth)}
    info = machine()
    OUT_JSON.write_text(
        json.dumps({"machine": info, "runs": results}, indent=2) + "\n",
        encoding="utf-8",
    )
    OUT_MD.write_text(report(results, info), encoding="utf-8")
    print(f"wrote {OUT_JSON} and {OUT_MD}")


if __name__ == "__main__":
    main()
