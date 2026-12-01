"""Build a compact, one-row-per-call plotting dataset from the full export."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from scenario_labels import add_plays_option, results_folder

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "checkpoint7/nfl-fourth-down").is_dir())
SOURCE = HERE / "final_report_results.csv"
OUTPUT = HERE / "model_performance.csv"

# Output names state units and distinguish run averages from per-call observations.
KEEP = {
    "plays": "play_set", "run": "run", "run_file": "run_file",
    "case_id": "case_id", "game_id": "game_id", "play_id": "play_id",
    "system": "scenario", "condition": "condition", "seed": "seed",
    "legacy_system": "legacy_scenario", "scenario_label": "scenario_label",
    "model_id": "model_id", "resolved_model": "resolved_model",
    "model_retired": "model_retired", "provider": "provider",
    "kind": "case_kind", "reference.stratum": "case_stratum",
    "quarter": "quarter", "quarter_seconds": "quarter_seconds",
    "ydstogo": "yards_to_go", "yardline_100": "yards_to_opponent_endzone",
    "score_differential": "score_differential", "actions_offered": "actions_offered",
    "recommended_action": "model_decision", "best": "nfl4th_best_action",
    "coach_action": "coach_action", "picked_best": "picked_best",
    "win_prob_given_up_pp": "decision_loss_pp", "worst_offered_pp": "worst_action_loss_pp",
    "reference.gap_pp": "best_vs_second_action_gap_pp",
    "reference.first_down_prob": "first_down_success_probability",
    "reference.fg_make_prob": "field_goal_success_probability",
    "reference.win_probability.try_for_first_down": "nfl4th_go_win_probability",
    "reference.win_probability.field_goal": "nfl4th_field_goal_win_probability",
    "reference.win_probability.punt": "nfl4th_punt_win_probability",
    "call_failed": "call_failed", "decision_valid": "decision_valid",
    "outcome": "outcome", "failure_reason": "failure_reason",
    "input_tokens": "input_tokens", "output_tokens": "output_tokens",
    "reasoning_tokens": "reasoning_tokens", "cost_usd": "api_cost_usd",
    "elapsed_s": "elapsed_s", "attempts": "attempts",
    "openrouter_latency_ms": "provider_first_token_latency_ms",
    "openrouter_generation_time_ms": "provider_generation_time_ms",
    "decoding_params.temperature": "temperature",
    "decoding_params.max_tokens": "max_output_tokens",
    "decoding_params.reasoning.enabled": "reasoning_enabled",
    "run_metadata.runtime.card": "gpu", "run_metadata.runtime.quantization": "quantization",
    "run_metadata.cost_usd_per_valid_decision": "run_average_cost_usd_per_valid_decision",
    "run_metadata.energy_wh_per_valid_decision": "run_average_energy_wh_per_valid_decision",
    "run_metadata.energy_above_idle_wh_per_valid_decision": "run_average_energy_above_idle_wh_per_valid_decision",
    "run_metadata.peak_gpu_memory_mib": "run_peak_gpu_memory_mib",
    "run_metadata.peak_system_memory_mib": "run_peak_system_memory_mib",
    "g_input.expected_points_by_action.try_for_first_down": "go_expected_points",
    "g_input.expected_points_by_action.field_goal": "field_goal_expected_points",
    "g_input.expected_points_by_action.punt": "punt_expected_points",
}
EXTRA = ["run_id", "action_order", "model_name", "model_family", "model_parameters_billions",
         "model_active_parameters_billions", "open_weights", "nfl4th_best_win_probability",
         "model_decision_win_probability", "strict_decision_loss_pp"]


def action_order(filename):
    if "rotation2" in filename:
        return "rotation_2"
    if "rotation3" in filename:
        return "rotation_3"
    if any(word in filename for word in ("reversed", "reordered", "position")):
        return "reversed"
    return "usual"


def build(plays=300):
    folder = results_folder(HERE, plays)
    source_path, output_path = folder / SOURCE.name, folder / OUTPUT.name
    facts = json.loads((ROOT / "checkpoint7/nfl-fourth-down/models/model_facts.json").read_text())["models"]
    n = failed = 0
    scenarios = Counter()
    with source_path.open(encoding="utf-8-sig", newline="") as source, output_path.open("w", encoding="utf-8-sig", newline="") as output:
        reader = csv.DictReader(source)
        assert set(KEEP) <= set(reader.fieldnames)
        writer = csv.DictWriter(output, fieldnames=list(KEEP.values()) + EXTRA)
        writer.writeheader()
        for raw in reader:
            row = {new: raw[old] for old, new in KEEP.items()}
            model = raw["model_id"]
            info = facts.get(model.split("#")[0], {})
            win_probs = {
                action: float(raw["reference.win_probability." + action])
                for action in ("try_for_first_down", "field_goal", "punt")
                if raw["reference.win_probability." + action] != ""
            }
            best_probability = win_probs[raw["best"]]
            assert best_probability == max(win_probs.values())
            decision_probability = win_probs.get(raw["recommended_action"])
            is_failed = raw["call_failed"] == "True"
            strict_loss = raw["worst_offered_pp"] if is_failed else raw["win_prob_given_up_pp"]
            assert strict_loss != ""
            if not is_failed:
                assert decision_probability is not None
                assert abs((best_probability - decision_probability) * 100 - float(strict_loss)) < 0.00001
            row.update({
                "run_id": Path(raw["run_file"]).stem,
                "action_order": action_order(raw["run_file"]),
                "model_name": model.split("/", 1)[-1],
                "model_family": "large_proprietary" if raw["legacy_system"] in ("E", "F") else "small_open_weight",
                "model_parameters_billions": info["parameters"] / 1e9 if info.get("parameters") else "",
                "model_active_parameters_billions": info["active_parameters"] / 1e9 if info.get("active_parameters") else "",
                "open_weights": info.get("open_weights", ""),
                "nfl4th_best_win_probability": best_probability,
                "model_decision_win_probability": decision_probability if decision_probability is not None else "",
                "strict_decision_loss_pp": strict_loss,
            })
            writer.writerow(row)
            n += 1
            failed += is_failed
            scenarios[raw["system"]] += 1
    with output_path.open(encoding="utf-8-sig", newline="") as handle:
        check = csv.DictReader(handle)
        assert not any("rationale" in key or "prompt" in key or "raw_output" in key or "reasoning_text" in key for key in check.fieldnames)
        assert sum(1 for _ in check) == n
    print(json.dumps({"file": str(output_path), "rows": n, "columns": len(KEEP) + len(EXTRA),
                      "failed_calls": failed, "scenarios": dict(scenarios), "bytes": output_path.stat().st_size}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    build(add_plays_option(parser).parse_args().plays)
