"""Evaluate component gates and threshold sensitivity for checkpoint 7 results.

This script consumes the deterministic output of nfl-fourth-down/score_trial.py.
It does not replace that scorer or recompute its statistical tests. It adds the
system-level checks proposed in WORKFLOW_DECOMPOSITION_AND_VALIDATION.md.

Example:
    python checkpoint7/evaluation/evaluate_system.py
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
DEFAULT_SPEC = HERE / "evaluation_spec.json"
DEFAULT_CALLS = HERE.parent / "nfl-fourth-down" / "results" / "scored_calls_200.csv"
DEFAULT_KEY = HERE.parent / "nfl-fourth-down" / "cases_200" / "key.json"
DEFAULT_MODEL_FACTS = HERE.parent / "nfl-fourth-down" / "models" / "model_facts.json"
DEFAULT_ORDER_REPORT = HERE.parent / "nfl-fourth-down" / "results" / "order_balanced_bc.md"
DEFAULT_JSON = HERE / "results" / "system_evaluation.json"
DEFAULT_MARKDOWN = HERE / "results" / "system_evaluation.md"

NFL_STUDY_DIR = HERE.parent / "nfl-fourth-down"
ML_BASELINE_DIR = NFL_STUDY_DIR / "ml_baseline"
sys.path.insert(0, str(NFL_STUDY_DIR))
sys.path.insert(0, str(ML_BASELINE_DIR))
import run_trial  # noqa: E402
from ml_baseline import game_range  # noqa: E402


ORDER_MODEL_IDS = {
    "Llama 3.2 1B": "meta-llama/llama-3.2-1b-instruct",
    "Llama 3.2 3B": "meta-llama/llama-3.2-3b-instruct",
    "Gemma 3 4B": "google/gemma-3-4b-it",
    "Command R7B": "cohere/command-r7b-12-2024",
    "Llama 3.1 8B": "meta-llama/llama-3.1-8b-instruct",
    "Ministral 8B": "mistralai/ministral-8b-2512",
}
RANGE_RE = re.compile(r"(-?\d+\.\d+) \((-?\d+\.\d+) to (-?\d+\.\d+)\)")


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else None


def repository_path(path):
    """Return a stable POSIX path relative to the repository root."""
    try:
        return Path(path).resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError as error:
        raise ValueError(f"input path is outside the repository: {path}") from error


def load_spec(path=DEFAULT_SPEC):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _optional_float(value):
    return None if value in (None, "", "None") else float(value)


def load_calls(path=DEFAULT_CALLS):
    rows = []
    with Path(path).open(newline="", encoding="utf-8") as handle:
        for raw in csv.DictReader(handle):
            row = dict(raw)
            row["deficit_pp"] = _optional_float(row.get("deficit_pp"))
            row["worst_pp"] = _optional_float(row.get("worst_pp"))
            rows.append(row)
    if not rows:
        raise ValueError(f"no scored calls found in {path}")
    return rows


def load_games(path=DEFAULT_KEY):
    """Return case_id -> game_id for whole-game uncertainty redraws."""
    cases = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    games = {case["case_id"]: case["game_id"] for case in cases}
    if not games:
        raise ValueError(f"no case-to-game mappings found in {path}")
    return games


def load_model_sizes(path=DEFAULT_MODEL_FACTS):
    """Return model_id -> total parameters in billions from the repository facts."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))["models"]
    sizes = {
        model_id: (
            facts["parameters"] / 1_000_000_000
            if facts.get("parameters") is not None
            else None
        )
        for model_id, facts in raw.items()
    }
    # The reasoning-off control uses the same published weights as its base model.
    for model_id, size in list(sizes.items()):
        sizes[f"{model_id}#reasoning-off"] = size
    return sizes


def always_try_baseline(path=DEFAULT_KEY):
    """Mean deficit of always trying for a first down, computed from the case key."""
    cases = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    deficits = []
    for case in cases:
        probabilities = case["win_probability"]
        if "try_for_first_down" not in probabilities:
            continue
        best = max(probabilities.values())
        deficits.append((best - probabilities["try_for_first_down"]) * 100)
    if not deficits:
        raise ValueError(f"no cases offer try_for_first_down in {path}")
    return mean(deficits)


def load_order_sensitivity(path=DEFAULT_ORDER_REPORT):
    """Read the pre-specified action-position-balanced B/C results."""
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 5 or cells[0] not in ORDER_MODEL_IDS:
            continue
        for condition, cell in (("none", cells[1]), ("components", cells[2])):
            match = RANGE_RE.search(cell.replace("**", ""))
            if not match:
                raise ValueError(f"cannot parse balanced-order result: {cell}")
            mean_pp, lo_pp, hi_pp = map(float, match.groups())
            rows.append(
                {
                    "model_id": ORDER_MODEL_IDS[cells[0]],
                    "condition": condition,
                    "mean_deficit_pp": mean_pp,
                    "deficit_95_lo_pp": lo_pp,
                    "deficit_95_hi_pp": hi_pp,
                    "plays": int(cells[4].split()[0]),
                }
            )
    if not rows:
        raise ValueError(f"no per-model balanced-order results found in {path}")
    return rows


def _strict_deficit(row):
    if row["outcome"] == "ok" and row["deficit_pp"] is not None:
        return row["deficit_pp"]
    if row["worst_pp"] is None:
        raise ValueError("invalid call is missing worst_pp")
    return row["worst_pp"]


def _strict_match(row):
    return row["outcome"] == "ok" and row.get("chosen") == row.get("best")


def repeat_agreement(rows):
    """Average modal share within each case, treating invalid as an outcome."""
    by_case = defaultdict(list)
    for row in rows:
        choice = row.get("chosen") if row["outcome"] == "ok" else "__invalid__"
        by_case[row["case_id"]].append(choice)
    shares = []
    for choices in by_case.values():
        shares.append(max(Counter(choices).values()) / len(choices))
    return mean(shares)


def summarize_group(
    rows, minimum_valid_rate, baseline_pp, primary_pp, games, range_fn=game_range
):
    attempts = len(rows)
    valid = sum(row["outcome"] == "ok" for row in rows)
    valid_rate = valid / attempts
    strict_values = [_strict_deficit(row) for row in rows]
    valid_rows = [row for row in rows if row["outcome"] == "ok"]
    try:
        valid_game_ids = [games[row["case_id"]] for row in valid_rows]
        strict_game_ids = [games[row["case_id"]] for row in rows]
    except KeyError as error:
        raise ValueError(f"no game mapping for case {error.args[0]}") from error
    valid_range = range_fn(
        [row["deficit_pp"] for row in valid_rows], valid_game_ids
    )
    strict_range = range_fn(strict_values, strict_game_ids)
    return {
        "attempts": attempts,
        "valid": valid,
        "valid_rate": valid_rate,
        "mean_deficit_pp_valid": valid_range[0],
        "valid_deficit_95_lo_pp": valid_range[1],
        "valid_deficit_95_hi_pp": valid_range[2],
        "mean_deficit_pp_strict": strict_range[0],
        "strict_deficit_95_lo_pp": strict_range[1],
        "strict_deficit_95_hi_pp": strict_range[2],
        "best_action_share_strict": mean(_strict_match(row) for row in rows),
        "mean_repeat_agreement": repeat_agreement(rows),
        "response_reliability_gate": valid_rate >= minimum_valid_rate,
        "beats_fixed_baseline": strict_range[0] < baseline_pp,
        "below_primary_critical_value": strict_range[2] < primary_pp,
    }


def evaluate(
    rows,
    spec,
    games=None,
    range_fn=game_range,
    model_sizes=None,
    baseline_pp=None,
    order_sensitivity=None,
    key_source=DEFAULT_KEY,
    model_facts_source=DEFAULT_MODEL_FACTS,
    order_report_source=DEFAULT_ORDER_REPORT,
):
    games = load_games() if games is None else games
    model_sizes = load_model_sizes() if model_sizes is None else model_sizes
    grouped = defaultdict(list)
    for row in rows:
        if row["model_id"] in run_trial.RETIRED:
            continue
        grouped[(row["model_id"], row["condition"])].append(row)

    baseline_pp = always_try_baseline() if baseline_pp is None else baseline_pp
    order_sensitivity = (
        load_order_sensitivity() if order_sensitivity is None else order_sensitivity
    )
    primary_pp = spec["primary_critical_value_pp"]
    summaries = []
    for (model, condition), group in sorted(grouped.items()):
        summary = summarize_group(
            group,
            spec["minimum_schema_valid_rate"],
            baseline_pp,
            primary_pp,
            games,
            range_fn,
        )
        summary.update(
            {
                "model_id": model,
                "condition": condition,
                "model_size_billions": model_sizes.get(model),
            }
        )
        numeric = spec["numeric_use_check"]
        summary["numeric_use_gate"] = (
            summary["strict_deficit_95_hi_pp"]
            <= numeric["maximum_mean_deficit_pp"]
            if condition == numeric["condition"]
            else None
        )
        summaries.append(summary)

    sensitivity = []
    for condition in spec["conditions"]:
        candidates = [s for s in summaries if s["condition"] == condition]
        for threshold in spec["critical_value_sensitivity_pp"]:
            passing = [
                s
                for s in candidates
                if s["response_reliability_gate"]
                and s["strict_deficit_95_hi_pp"] < threshold
                and s["model_size_billions"] is not None
            ]
            passing.sort(key=lambda s: (s["model_size_billions"], s["model_id"]))
            sensitivity.append(
                {
                    "condition": condition,
                    "critical_value_pp": threshold,
                    "smallest_passing_model": passing[0]["model_id"] if passing else None,
                    "smallest_passing_size_billions": (
                        passing[0]["model_size_billions"] if passing else None
                    ),
                }
            )

    balanced_order = []
    summary_index = {(s["model_id"], s["condition"]): s for s in summaries}
    for row in order_sensitivity:
        if row["model_id"] in run_trial.RETIRED:
            continue
        item = dict(row)
        item["below_primary_critical_value"] = row["deficit_95_hi_pp"] < primary_pp
        usual = summary_index.get((row["model_id"], row["condition"]))
        item["usual_order_below_primary_critical_value"] = (
            usual["below_primary_critical_value"] if usual else None
        )
        item["conclusion_changes_after_balancing"] = (
            usual is not None
            and item["below_primary_critical_value"]
            != usual["below_primary_critical_value"]
        )
        balanced_order.append(item)

    return {
        "spec_version": spec["spec_version"],
        "spec_status": spec["status"],
        "invalid_reply_policy": spec["invalid_reply_policy"],
        "fixed_baseline": {
            "name": spec["meaningful_fixed_baseline"]["name"],
            "mean_deficit_pp": baseline_pp,
            "source": repository_path(key_source),
        },
        "model_size_source": repository_path(model_facts_source),
        "summaries": summaries,
        "primary_gate_basis": "strict_invalid_policy_before_adjustment_usual_order",
        "threshold_sensitivity": sensitivity,
        "threshold_sensitivity_basis": "strict_invalid_policy_before_adjustment_usual_order",
        "action_order_sensitivity": {
            "source": repository_path(order_report_source),
            "method": "per-play mean across every applicable action position",
            "adjustment_status": "before_adjustment",
            "rows": balanced_order,
        },
        "manual_gates": [
            {"gate": gate, "status": "not_evaluated", "reason": "labels not supplied"}
            for gate in spec["manual_gates"]
        ],
    }


def _short(model_id):
    return model_id.split("/", 1)[-1]


def _yes_no(value):
    if value is None:
        return "not applicable"
    return "pass" if value else "fail"


def render_markdown(result, spec):
    lines = [
        "# Checkpoint 7 system evaluation",
        "",
        f"Specification: `{result['spec_version']}` ({result['spec_status']}).",
        f"Invalid replies count as the worst offered action. The minimum schema-valid rate is {spec['minimum_schema_valid_rate']:.0%}.",
        f"The fixed baseline is computed from the 200-play key: always trying for a first down gives up {result['fixed_baseline']['mean_deficit_pp']:.2f} points.",
        "",
        "This report applies mechanical gates only. A system cannot receive an overall pass until the manual evidence and reference-validation gates are labeled.",
        "",
        "## Component results",
        "",
        "| Model | Condition | Valid | Valid-reply deficit (95% range) | Strict deficit (95% range) | Best-action share | Repeat agreement | Response gate | Beats fixed baseline | Numeric-use gate (strict; before adjustment, usual order) |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---|",
    ]
    condition_names = spec["conditions"]
    ordered = sorted(
        result["summaries"],
        key=lambda x: (x["model_size_billions"] or 999, x["model_id"], x["condition"]),
    )
    for row in ordered:
        lines.append(
            "| {model} | {condition} | {valid}/{attempts} ({rate:.1%}) | {valid_deficit:.2f} ({lo:.2f} to {hi:.2f}) | {deficit} | "
            "{best:.1%} | {agreement:.1%} | {response} | {baseline} | {numeric} |".format(
                model=_short(row["model_id"]),
                condition=condition_names.get(row["condition"], row["condition"]),
                valid=row["valid"],
                attempts=row["attempts"],
                rate=row["valid_rate"],
                valid_deficit=row["mean_deficit_pp_valid"],
                lo=row["valid_deficit_95_lo_pp"],
                hi=row["valid_deficit_95_hi_pp"],
                deficit="{:.2f} ({:.2f} to {:.2f})".format(
                    row["mean_deficit_pp_strict"],
                    row["strict_deficit_95_lo_pp"],
                    row["strict_deficit_95_hi_pp"],
                ),
                best=row["best_action_share_strict"],
                agreement=row["mean_repeat_agreement"],
                response=_yes_no(row["response_reliability_gate"]),
                baseline=_yes_no(row["beats_fixed_baseline"]),
                numeric=_yes_no(row["numeric_use_gate"]),
            )
        )

    lines.extend(
        [
            "",
            "## Threshold sensitivity (before adjustment, usual order)",
            "",
            "These provisional results use the strict invalid-reply policy and are not Holm-adjusted. A blank result means no tested model passes both the response-reliability gate and the stated critical value.",
            "",
            "| Condition | Critical value | Smallest passing model | Size (billions) |",
            "|---|---:|---|---:|",
        ]
    )
    for row in result["threshold_sensitivity"]:
        model = _short(row["smallest_passing_model"]) if row["smallest_passing_model"] else "none"
        size = row["smallest_passing_size_billions"]
        lines.append(
            f"| {condition_names.get(row['condition'], row['condition'])} | {row['critical_value_pp']:.1f} | {model} | {size if size is not None else '-'} |"
        )

    lines.extend(
        [
            "",
            "## Action-order sensitivity",
            "",
            "These results use the repository's pre-specified balanced-order analysis before a Holm adjustment: each play is averaged across every applicable action position. A change means that balancing positions reverses the provisional pass/fail conclusion at the primary critical value.",
            "",
            "| Model | Condition | Balanced-order valid-reply deficit (95% range) | Primary gate (before adjustment) | Changes usual-order conclusion |",
            "|---|---|---:|---|---|",
        ]
    )
    for row in result["action_order_sensitivity"]["rows"]:
        lines.append(
            "| {model} | {condition} | {mean:.2f} ({lo:.2f} to {hi:.2f}) | {gate} | {changed} |".format(
                model=_short(row["model_id"]),
                condition=condition_names.get(row["condition"], row["condition"]),
                mean=row["mean_deficit_pp"],
                lo=row["deficit_95_lo_pp"],
                hi=row["deficit_95_hi_pp"],
                gate=_yes_no(row["below_primary_critical_value"]),
                changed="yes" if row["conclusion_changes_after_balancing"] else "no",
            )
        )

    lines.extend(["", "## Manual gates", ""])
    for gate in result["manual_gates"]:
        lines.append(f"- `{gate['gate']}`: **not evaluated** ({gate['reason']}).")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--calls", default=str(DEFAULT_CALLS))
    parser.add_argument("--key", default=str(DEFAULT_KEY))
    parser.add_argument("--model-facts", default=str(DEFAULT_MODEL_FACTS))
    parser.add_argument("--order-report", default=str(DEFAULT_ORDER_REPORT))
    parser.add_argument("--spec", default=str(DEFAULT_SPEC))
    parser.add_argument("--json-out", default=str(DEFAULT_JSON))
    parser.add_argument("--markdown-out", default=str(DEFAULT_MARKDOWN))
    args = parser.parse_args()

    spec = load_spec(args.spec)
    order_sensitivity = load_order_sensitivity(args.order_report)
    result = evaluate(
        load_calls(args.calls),
        spec,
        load_games(args.key),
        model_sizes=load_model_sizes(args.model_facts),
        baseline_pp=always_try_baseline(args.key),
        order_sensitivity=order_sensitivity,
        key_source=args.key,
        model_facts_source=args.model_facts,
        order_report_source=args.order_report,
    )
    json_out = Path(args.json_out)
    markdown_out = Path(args.markdown_out)
    json_out.parent.mkdir(parents=True, exist_ok=True)
    markdown_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    markdown_out.write_text(render_markdown(result, spec), encoding="utf-8")
    print(f"wrote {json_out}")
    print(f"wrote {markdown_out}")


if __name__ == "__main__":
    main()
