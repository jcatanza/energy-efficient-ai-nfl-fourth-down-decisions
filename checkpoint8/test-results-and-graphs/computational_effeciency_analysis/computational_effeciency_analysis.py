"""Aggregate the checkpoint8 graph cohort and its checkpoint7 efficiency measurements."""

import argparse
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
ROOT = REPORT.parents[1]
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
RESULTS = STUDY / "results"
sys.path[:0] = [str(REPORT), str(STUDY / "colab")]

from model_performance import action_order
from qwen_colab_run_figures import figures
from scenario_labels import LABELS, NEW_TO_LEGACY, add_plays_option, results_folder

SOURCE = REPORT / "final_report_results.csv"
OUTPUT = Path(__file__).with_suffix(".csv")
QWEN = "qwen/qwen-2.5-7b-instruct"
SESSION_FILE = RESULTS / "session_qwen35_reasoning_heuristics_every_order.json"

CALL_METRICS = {
    "elapsed_s": "latency_s",
    "reasoning_tokens": "reasoning_tokens",
    "attempts": "attempts",
    "cost_usd": "api_cost_usd",
    "openrouter_latency_ms": "provider_first_token_latency_ms",
    "openrouter_generation_time_ms": "provider_generation_time_ms",
}
MONITOR_FIELDS = {
    "seconds of calls": "inference_time_s",
    "idle power (W)": "idle_power_w",
    "mean power during calls (W)": "mean_power_during_run_w",
    "energy during calls (Wh)": "gpu_energy_wh",
    "energy above idle (Wh)": "gpu_energy_above_idle_wh",
    "peak card memory (MiB)": "peak_gpu_memory_mib",
    "peak system memory (MiB)": "peak_system_memory_mib",
}
SESSIONS = {
    "qwen25_l4": ("monitor_every_order_qwen_colab", "NVIDIA L4", 1.12, 43),
    "qwen25_expected_points": ("g_no_labels/monitor_g_no_labels_every_order_qwen_colab", "NVIDIA L4", 0.93, 72),
    "qwen25_rules": ("monitor_heuristics_every_order_qwen_colab", "NVIDIA A100", 10.65, 59),
    "qwen35_rules_first": (None, "NVIDIA A100-SXM4-40GB", 17.45, 65),
    "qwen35_rules_restart": (
        "monitor_qwen35_reasoning_heuristics_every_order", "NVIDIA A100-SXM4-80GB", 3.25, 65
    ),
}
# The Colab sessions on the 149 extra plays (--plays 449). The name is the one in the session's
# monitor, session and CodeCarbon files in results/extra/colab/. The card and the units come from
# the session file, and the study log entry is 79.
EXTRA_SESSIONS = {
    "extra_qwen25_abc": "extra_abc",
    "extra_qwen25_de": "extra_de",
    "extra_qwen35_de": "qwen35_reasoning_extra_de",
}


def session_id(filename, timestamp, restart):
    if filename.startswith("extra/colab/"):
        if filename.endswith("_qwen35_reasoning_colab.jsonl"):
            return "extra_qwen35_de"
        return "extra_qwen25_abc" if "trial_extra_abc_" in filename else "extra_qwen25_de"
    if filename.startswith("colab_gemma4/"):
        return "gemma4_awq"
    if filename.endswith("_qwen35_reasoning_colab.jsonl"):
        return "qwen35_rules_restart" if timestamp >= restart else "qwen35_rules_first"
    if filename.endswith("_qwen_colab.jsonl"):
        if filename.startswith("g_no_labels/"):
            return "qwen25_expected_points"
        if filename.startswith("trial_heuristics_"):
            return "qwen25_rules"
        if filename != "trial_200_qwen_colab.jsonl":
            return "qwen25_l4"
    return ""


def read_groups(restart, source=SOURCE):
    groups = defaultdict(list)
    excluded = Counter()
    identities = set()
    csv.field_size_limit(sys.maxsize)
    with source.open(encoding="utf-8-sig", newline="") as handle:
        for raw in csv.DictReader(handle):
            file, model = raw["run_file"], raw["model_id"]
            if raw["model_retired"] == "True":
                excluded["retired_model"] += 1
                continue
            if (model == QWEN and file == "trial_200.jsonl") or "usual_rerun" in file:
                excluded["replaced_or_rerun"] += 1
                continue
            scenario = raw["system"]
            assert raw["scenario_label"] == LABELS[scenario]
            assert raw["legacy_system"] == NEW_TO_LEGACY[scenario]
            identity = (file, model, raw["case_id"], raw["condition"], raw["seed"])
            assert identity not in identities, identity
            identities.add(identity)
            timestamp = datetime.fromisoformat(raw["timestamp"]).timestamp()
            session = session_id(file, timestamp, restart)
            values = {new: float(raw[old]) for old, new in CALL_METRICS.items() if raw[old] != ""}
            assert all(math.isfinite(value) and value >= 0 for value in values.values()), identity
            values.update(valid=raw["call_failed"] == "False", timestamp=timestamp,
                          provider=raw["provider"])
            groups[scenario, raw["plays"], file, model, session].append(values)
    return groups, excluded


def distribution(values, prefix):
    if not values:
        return {f"{prefix}_n": 0}
    ordered = sorted(values)
    rank = (len(ordered) - 1) * 0.9
    lo = math.floor(rank)
    p90 = ordered[lo] + (ordered[math.ceil(rank)] - ordered[lo]) * (rank - lo)
    return {
        f"{prefix}_n": len(ordered),
        f"{prefix}_mean": statistics.fmean(ordered),
        f"{prefix}_median": statistics.median(ordered),
        f"{prefix}_p90": p90,
    }


def model_columns(model, facts, gemma=False):
    info = facts.get(model.split("#")[0], {})
    name = model.split("/", 1)[-1]
    sizes = {
        f"model_{key}_billions": info[key] / 1e9
        for key in ("parameters", "active_parameters") if info.get(key)
    }
    return dict(model_id=model, model_label=name + (" [Colab 4-bit]" if gemma else ""), **sizes)


def call_summary(key, calls, facts):
    scenario, plays, filename, model, session = key
    valid = [call for call in calls if call["valid"]]
    platform = "Colab" if session or filename.endswith("_qwen_colab.jsonl") else "OpenRouter"
    row = {
        "row_type": "call_group",
        "scenario": scenario,
        "scenario_label": LABELS[scenario],
        "legacy_scenario": NEW_TO_LEGACY[scenario],
        "play_set": plays,
        "action_order": action_order(filename),
        "run_file": filename,
        "measurement_session": session,
        "platform": platform,
        "providers": " | ".join(sorted({c["provider"] for c in calls if c["provider"]})),
        "model_family": "large_proprietary" if scenario.startswith("Large") else "small_open_weight",
        "calls": len(calls),
        "valid_decisions": len(valid),
        "failed_calls": len(calls) - len(valid),
        "source_files": str((RESULTS / filename).relative_to(ROOT)),
        **model_columns(model, facts, session == "gemma4_awq"),
    }
    for metric in CALL_METRICS.values():
        readings = [c[metric] for c in calls if metric in c]
        row.update(distribution(readings, metric))
        if readings and metric in ("reasoning_tokens", "api_cost_usd"):
            row[f"{metric}_total"] = sum(readings)
    for metric in ("latency_s", "reasoning_tokens"):
        row.update(distribution([c[metric] for c in valid if metric in c], f"valid_{metric}"))
    return row


def codecarbon_columns(path):
    """CodeCarbon's one reading of a session, in watt-hours, watts and seconds."""
    with path.open(newline="") as handle:
        reading, = csv.DictReader(handle)
    columns = {}
    for key in ("gpu", "cpu", "ram"):
        columns[f"codecarbon_{key}_energy_wh"] = float(reading[f"{key}_energy"]) * 1000
        columns[f"codecarbon_{key}_power_w"] = float(reading[f"{key}_power"])
    columns["codecarbon_total_energy_wh"] = float(reading["energy_consumed"]) * 1000
    columns["codecarbon_window_s"] = float(reading["duration"])
    return columns


def hardware_summary(session, groups, facts, restart):
    files = sorted({key[2] for key, _ in groups})
    scenarios = sorted({key[0] for key, _ in groups})
    models = {key[3] for key, _ in groups}
    assert len(models) == 1, session
    calls = [c for _, calls in groups for c in calls]
    valid = sum(c["valid"] for c in calls)
    paths = [RESULTS / file for file in files]
    row = {
        "row_type": "colab_session",
        "measurement_session": session,
        "scenarios_covered": " | ".join(scenarios),
        "platform": "Colab",
        "model_family": "small_open_weight",
        "measured_session_calls": len(calls),
        "measured_session_valid_decisions": valid,
        "call_files_covered": " | ".join(files),
        **model_columns(models.pop(), facts, session == "gemma4_awq"),
    }
    sources = []
    if session == "gemma4_awq":
        summary = RESULTS / "colab_gemma4/run_info_awq-4bit_full.json"
        sources.append(summary)
        info = json.loads(summary.read_text())
        assert (len(calls), valid) == (info["calls"], info["valid_replies"])
        row.update({name: info[name] for name in (
            "inference_time_s", "idle_power_w", "mean_power_during_run_w",
            "peak_gpu_memory_mib", "peak_system_memory_mib", "session_hours", "compute_units",
            "ttft_mean_s", "ttft_median_s", "ttft_p90_s", "tokens_per_second_after_first",
        )})
        row.update(gpu_energy_wh=info["energy_wh"],
                   gpu_energy_above_idle_wh=info["energy_above_idle_wh"],
                   session_cost_usd=info["cost_usd"], gpu=info["runtime"]["card"],
                   concurrent_workers=info["runtime"]["workers"],
                   tokenizer_reasoning_tokens_total=info["reasoning_tokens_total"],
                   tokenizer_reasoning_tokens_per_valid_decision=info["reasoning_tokens_per_valid_reply"])
    elif session in EXTRA_SESSIONS:
        name = EXTRA_SESSIONS[session]
        folder = RESULTS / "extra" / "colab"
        session_file = folder / f"session_{name}.json"
        info = json.loads(session_file.read_text())
        monitor_file = folder / f"monitor_{name}.csv"
        sources.extend([STUDY / "study_log.md", session_file, monitor_file])
        row.update(gpu=info["gpu"], study_log_entry=79)
        # A session file holds text, not a number, where a value was not recorded or typed.
        for original, new in (("hours", "session_hours"), ("units", "compute_units"),
                              ("cost_usd", "session_cost_usd")):
            if isinstance(info.get(original), (int, float)):
                row[new] = info[original]
        result = figures(monitor_file, paths)
        assert (len(calls), valid) == (result["calls"], result["valid replies"]), session
        for original, new in MONITOR_FIELDS.items():
            if original in result and isinstance(result[original], (int, float)):
                row[new] = result[original]
        carbon = folder / f"codecarbon_{name}.csv"
        if carbon.exists():
            sources.append(carbon)
            row.update(codecarbon_columns(carbon))
    else:
        monitor, gpu, units, entry = SESSIONS[session]
        row.update(gpu=gpu, compute_units=units, session_cost_usd=round(units * 0.10, 3),
                   study_log_entry=entry)
        sources.append(STUDY / "study_log.md")
        if session == "qwen25_rules":
            row["job_cost_estimate_usd"] = 0.20
        if session == "qwen35_rules_restart":
            sources.append(SESSION_FILE)
            row["session_hours"] = json.loads(SESSION_FILE.read_text())["hours"]
        if monitor:
            monitor_file = RESULTS / f"{monitor}.csv"
            sources.append(monitor_file)
            result = figures(monitor_file, paths, restart if session.endswith("_restart") else None)
            assert (len(calls), valid) == (result["calls"], result["valid replies"]), session
            for original, new in MONITOR_FIELDS.items():
                if original in result and isinstance(result[original], (int, float)):
                    row[new] = result[original]
    if session == "qwen25_expected_points":
        session_file = RESULTS / "g_no_labels/session_g_no_labels_every_order_qwen_colab.json"
        sources.append(session_file)
        row["session_hours"] = json.loads(session_file.read_text())["hours"]
    if session in ("qwen25_expected_points", "qwen25_rules", "qwen35_rules_restart"):
        carbon = RESULTS / f"{monitor.replace('monitor_', 'codecarbon_', 1)}.csv"
        sources.append(carbon)
        row.update(codecarbon_columns(carbon))
    if valid:
        for field in ("inference_time_s", "gpu_energy_wh", "gpu_energy_above_idle_wh",
                      "session_cost_usd", "job_cost_estimate_usd"):
            if field in row:
                row[f"{field}_per_valid_decision"] = row[field] / valid
    row["source_files"] = " | ".join(str(p.relative_to(ROOT)) for p in sources)
    return row


def build(plays=300):
    folder = results_folder(REPORT, plays)
    output = OUTPUT if plays == 300 else folder / HERE.name / OUTPUT.name
    output.parent.mkdir(exist_ok=True)
    facts = json.loads((STUDY / "models/model_facts.json").read_text())["models"]
    restart = datetime.fromisoformat(json.loads(SESSION_FILE.read_text())["runtime_start_utc"]).timestamp()
    groups, excluded = read_groups(restart, folder / SOURCE.name)
    rows = [call_summary(key, calls, facts) for key, calls in sorted(groups.items())]
    assert set(LABELS) == {row["scenario"] for row in rows}
    sessions = defaultdict(list)
    for key, calls in groups.items():
        if key[-1]:
            sessions[key[-1]].append((key, calls))
    rows.extend(hardware_summary(session, groups, facts, restart)
                for session, groups in sorted(sessions.items()))
    fields = list(dict.fromkeys(key for row in rows for key in row))
    temporary = output.with_suffix(".csv.tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(output)
    print(f"{len(groups):,} call groups, {sum(map(len, groups.values())):,} calls, "
          f"{len(sessions)} Colab sessions. Excluded: {dict(excluded)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    build(add_plays_option(parser).parse_args().plays)
