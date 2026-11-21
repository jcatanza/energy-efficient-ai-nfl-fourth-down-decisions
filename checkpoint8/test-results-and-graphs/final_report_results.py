"""Export final-report-scope decision calls without changing checkpoint7 sources."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
from scenario_labels import LEGACY_TO_NEW, LABELS
ROOT = next(p for p in HERE.parents if (p / "checkpoint7/nfl-fourth-down").is_dir())
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY))
import run_trial as rt
import score_trial as st


def add_g_rows(source, results):
    """Read G directly until upstream all_replies incorporates its pending runs."""
    known = {r["run_file"] for r in source}
    key = {}
    facts = {}
    for folder in ("cases_200", "cases_between"):
        path = STUDY / folder / "key.json"
        key.update(st.load_key(path))
        facts.update({r["case_id"]: r for r in json.loads(path.read_text())["cases"]})
    rename = {"deficit_pp": "win_prob_given_up_pp", "worst_pp": "worst_offered_pp",
              "match": "picked_best"}
    for path in sorted(results.glob("trial_g_*.jsonl")):
        if path.name in known or "pilot" in path.name:
            continue
        raw_records = list(rt.latest_records(path).values())
        assert all(r["condition"] == "risk" for r in raw_records), path
        for raw, scored in zip(raw_records, st.score_calls(raw_records, key)):
            reference = facts[raw["case_id"]]
            row = {
                "plays": "100 between plays" if "between" in path.name else "200 test plays",
                "run": "System G, " + ("Qwen 2.5 7B on Colab" if "qwen_colab" in path.name else "OpenRouter"),
                "run_file": path.name, "system": "G",
                "game_id": reference["game_id"], "play_id": reference["play_id"],
                **reference["state"],
                "actions_offered": " / ".join(sorted(reference["win_probability"])),
                "coach_action": reference["coach_action"],
                **{rename.get(k, k): v for k, v in scored.items()},
            }
            source.append(row)


def qwen_g_metadata(results):
    """Use the upstream monitor calculation; session cost is reported in log entry 48."""
    paths = sorted(results.glob("trial_g_*_qwen_colab.jsonl"))
    if not paths:
        return {}
    sys.path.insert(0, str(STUDY / "colab"))
    from qwen_colab_run_figures import figures

    measurements = figures(results / "monitor_g_every_order_qwen_colab.csv", paths)
    rename = {
        "calls": "calls", "valid replies": "valid_replies", "seconds of calls": "inference_time_s",
        "idle power (W)": "idle_power_w", "mean power during calls (W)": "mean_power_during_run_w",
        "energy during calls (Wh)": "energy_wh", "energy above idle (Wh)": "energy_above_idle_wh",
        "peak card memory (MiB)": "peak_gpu_memory_mib",
        "peak system memory (MiB)": "peak_system_memory_mib",
        "tokens in per call": "input_tokens_per_call", "tokens out per call": "output_tokens_per_call",
        "median latency per call (s)": "latency_median_s",
    }
    metadata = {new: measurements.get(old) for old, new in rename.items()}
    valid = metadata["valid_replies"]
    # Human-reported session consumption, not an API bill or per-call estimate.
    metadata.update({"compute_units": 1.57, "cost_usd": 1.57 * 0.10,
                     "cost_usd_per_valid_decision": 1.57 * 0.10 / valid,
                     "cost_scope": "Entire Colab session including setup; reported in study log entry 48",
                     "energy_scope": "During calls only; computed from saved GPU monitor",
                     "runtime": {"card": "A100"}})
    for metric in ("energy_wh", "energy_above_idle_wh"):
        if isinstance(metadata.get(metric), (int, float)):
            metadata[metric + "_per_valid_decision"] = metadata[metric] / valid
    return metadata


def qwen_heuristics_metadata(results):
    """Reported Colab session cost and saved monitor/CodeCarbon data, entry 59."""
    paths = sorted(results.glob("trial_heuristics_*_qwen_colab.jsonl"))
    if not paths:
        return {}
    sys.path.insert(0, str(STUDY / "colab"))
    from qwen_colab_run_figures import figures

    measurements = figures(results / "monitor_heuristics_every_order_qwen_colab.csv", paths)
    rename = {
        "calls": "calls", "valid replies": "valid_replies", "seconds of calls": "inference_time_s",
        "idle power (W)": "idle_power_w", "mean power during calls (W)": "mean_power_during_run_w",
        "energy during calls (Wh)": "energy_wh", "energy above idle (Wh)": "energy_above_idle_wh",
        "peak card memory (MiB)": "peak_gpu_memory_mib", "peak system memory (MiB)": "peak_system_memory_mib",
        "tokens in per call": "input_tokens_per_call", "tokens out per call": "output_tokens_per_call",
        "median latency per call (s)": "latency_median_s",
    }
    metadata = {new: measurements.get(old) for old, new in rename.items()}
    valid = metadata["valid_replies"]
    metadata.update({
        "compute_units": 10.65, "cost_usd": 10.65 * .10,
        "cost_usd_per_valid_decision": 10.65 * .10 / valid,
        "cost_scope": "Whole Colab session including setup and idle time; study log entry 59",
        "energy_scope": "During calls only; computed from saved GPU monitor",
        "job_compute_units_estimate": 2.0, "job_cost_estimate_usd": .20,
        "job_cost_estimate_usd_per_valid_decision": .20 / valid,
        "job_cost_estimate_source": "Approximate job share approved in study log entry 59",
        "runtime": {"card": "A100"},
    })
    for metric in ("energy_wh", "energy_above_idle_wh"):
        if isinstance(metadata.get(metric), (int, float)):
            metadata[metric + "_per_valid_decision"] = metadata[metric] / valid
    carbon = results / "codecarbon_heuristics_every_order_qwen_colab.csv"
    with carbon.open(newline="", encoding="utf-8-sig") as handle:
        metadata["codecarbon_report"] = list(csv.DictReader(handle))
    return metadata


def flatten(value, prefix):
    """Expose nested object fields as CSV columns; keep lists as JSON cells."""
    result = {}
    if isinstance(value, dict) and value:
        for key, item in value.items():
            result.update(flatten(item, f"{prefix}.{key}"))
    else:
        result[prefix] = value
    return result


def cell(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return value


def build():
    results = STUDY / "results"
    with (results / "all_replies.csv").open(newline="", encoding="utf-8") as handle:
        source = list(csv.DictReader(handle))
    # Keep legacy column order even when direct G rows have extra fields.
    fields = list(source[0])
    add_g_rows(source, results)
    # G is already loaded directly above, preserving existing run labels/row order.
    # Read only the new heuristic conditions from the upstream companion CSV.
    with (results / "all_replies_g_heuristics.csv").open(newline="", encoding="utf-8-sig") as handle:
        source.extend(r for r in csv.DictReader(handle) if r["system"] in ("B+H", "C+H"))
    g_inputs = json.loads((STUDY / "system_g/g_inputs.json").read_text())["cases"]
    g_metadata = qwen_g_metadata(results)
    h_metadata = qwen_heuristics_metadata(results)
    keys = {}
    for name in ("cases_200", "cases_between"):
        data = json.loads((STUDY / name / "key.json").read_text())
        keys.update({case["case_id"]: case for case in data["cases"]})
    records = {}
    exported = []
    excluded = Counter()
    raw_fields = set()
    for scored in source:
        filename = scored["run_file"]
        if "colab_nimble/" in filename or "colab_tev1/" in filename:
            excluded["Nimble/Tev1 and paired base models"] += 1
            continue
        if "pilot" in filename:
            excluded["Pilots"] += 1
            continue
        if scored["plays"] == "50 study plays":
            excluded["Standalone prototype / reason-first experiment"] += 1
            continue
        if filename not in records:
            records[filename] = rt.latest_records(results / filename)
        identity = (scored["model_id"], scored["case_id"], scored["condition"], int(scored["seed"]))
        raw = records[filename][identity]
        if scored.get("timestamp"):
            assert str(raw["timestamp"]) == scored["timestamp"], identity
        reference = keys[scored["case_id"]]
        actions = reference["win_probability"]
        decision = raw.get("recommended_action")
        valid_decision = isinstance(decision, str) and decision in actions
        failed = bool(raw.get("call_error")) or raw.get("outcome") != "ok" or not valid_decision
        row = dict(scored)
        # Original raw fields retain their original names and values, even when empty.
        row.update(raw)
        raw_fields.update(raw)
        row.update({
            "call_failed": failed,
            "decision_valid": valid_decision,
            "failure_reason": (
                "call_error" if raw.get("call_error") else
                raw.get("outcome") if raw.get("outcome") != "ok" else
                "invalid_or_missing_decision" if not valid_decision else ""
            ),
            "model_retired": raw["model_id"] in rt.RETIRED,
            "source_file": str((results / filename).relative_to(ROOT)),
        })
        # Keep original nested cells AND expose their individual fields.
        for key, value in raw.items():
            if isinstance(value, dict):
                row.update(flatten(value, key))
        row.update(flatten(reference, "reference"))
        if raw["condition"] == "risk":
            row.update(flatten(g_inputs[raw["case_id"]], "g_input"))
        if filename.startswith("trial_g_") and "qwen_colab" in filename:
            row["run_metadata_source"] = (
                "checkpoint7/nfl-fourth-down/results/monitor_g_every_order_qwen_colab.csv; "
                "checkpoint7/nfl-fourth-down/study_log.md entry 48"
            )
            row.update(flatten(g_metadata, "run_metadata"))
        if filename.startswith("trial_heuristics_") and "qwen_colab" in filename:
            row["run_metadata_source"] = (
                "checkpoint7/nfl-fourth-down/results/monitor_heuristics_every_order_qwen_colab.csv; "
                "checkpoint7/nfl-fourth-down/results/codecarbon_heuristics_every_order_qwen_colab.csv; "
                "checkpoint7/nfl-fourth-down/study_log.md entry 59"
            )
            row.update(flatten(h_metadata, "run_metadata"))
        if filename.startswith("colab_gemma4/"):
            metadata_file = results / "colab_gemma4/run_info_awq-4bit_full.json"
            row["run_metadata_source"] = str(metadata_file.relative_to(ROOT))
            row.update(flatten(json.loads(metadata_file.read_text()), "run_metadata"))
        row["legacy_system"] = row["system"]
        row["legacy_run"] = row["run"]
        row["system"] = LEGACY_TO_NEW[row["legacy_system"]]
        row["scenario_label"] = LABELS[row["system"]]
        row["run"] = row["scenario_label"] + " | " + Path(filename).stem
        exported.append(row)
    assert len(exported) == len(source) - sum(excluded.values())
    assert len({(r["source_file"], r["model_id"], r["case_id"], r["condition"], r["seed"]) for r in exported}) == len(exported)
    fields += sorted(set().union(*(r.keys() for r in exported)) - set(fields))
    assert raw_fields <= set(fields)
    output = HERE / "final_report_results.csv"
    temporary = output.with_suffix(".csv.tmp")
    with temporary.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: cell(v) for k, v in row.items()} for row in exported)
    # Stream verification so full response text is not loaded into memory twice.
    restored_count = restored_failed = 0
    with temporary.open(newline="", encoding="utf-8-sig") as handle:
        for row, saved in zip(exported, csv.DictReader(handle), strict=True):
            restored_count += 1
            restored_failed += saved["call_failed"] == "True"
            for key in raw_fields:
                assert saved[key] == str(cell(row.get(key))), (row["source_file"], key)
    assert restored_count == len(exported)
    assert restored_failed == sum(r["call_failed"] for r in exported)
    temporary.replace(output)
    print(json.dumps({
        "output": str(output), "rows": len(exported), "columns": len(fields),
        "failed": sum(r["call_failed"] for r in exported),
        "systems": dict(Counter(r["system"] for r in exported)),
        "source_files": len({r["source_file"] for r in exported}),
        "excluded": dict(excluded), "bytes": output.stat().st_size,
    }, indent=2))


if __name__ == "__main__":
    build()
