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
import sys
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT_SPEC = HERE / "evaluation_spec.json"
DEFAULT_CALLS = HERE.parent / "nfl-fourth-down" / "results" / "scored_calls_200.csv"
DEFAULT_KEY = HERE.parent / "nfl-fourth-down" / "cases_200" / "key.json"
DEFAULT_JSON = HERE / "results" / "system_evaluation.json"
DEFAULT_MARKDOWN = HERE / "results" / "system_evaluation.md"

ML_BASELINE_DIR = HERE.parent / "nfl-fourth-down" / "ml_baseline"
sys.path.insert(0, str(ML_BASELINE_DIR))
from ml_baseline import game_range  # noqa: E402


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else None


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
    strict_deficit = mean(_strict_deficit(row) for row in rows)
    valid_rows = [row for row in rows if row["outcome"] == "ok"]
    try:
        game_ids = [games[row["case_id"]] for row in valid_rows]
    except KeyError as error:
        raise ValueError(f"no game mapping for case {error.args[0]}") from error
    deficit_range = range_fn(
        [row["deficit_pp"] for row in valid_rows], game_ids
    )
    return {
        "attempts": attempts,
        "valid": valid,
        "valid_rate": valid_rate,
        "mean_deficit_pp_valid": deficit_range[0],
        "deficit_95_lo_pp": deficit_range[1],
        "deficit_95_hi_pp": deficit_range[2],
        "mean_deficit_pp_strict": strict_deficit,
        "best_action_share_strict": mean(_strict_match(row) for row in rows),
        "mean_repeat_agreement": repeat_agreement(rows),
        "response_reliability_gate": valid_rate >= minimum_valid_rate,
        "beats_fixed_baseline": strict_deficit < baseline_pp,
        "below_primary_critical_value": deficit_range[2] < primary_pp,
    }


def evaluate(rows, spec, games=None, range_fn=game_range):
    games = load_games() if games is None else games
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["model_id"], row["condition"])].append(row)

    baseline_pp = spec["meaningful_fixed_baseline"]["mean_deficit_pp"]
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
                "model_size_billions": spec["model_size_billions"].get(model),
            }
        )
        numeric = spec["numeric_use_check"]
        summary["numeric_use_gate"] = (
            summary["deficit_95_hi_pp"] <= numeric["maximum_mean_deficit_pp"]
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
                and s["deficit_95_hi_pp"] < threshold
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

    return {
        "spec_version": spec["spec_version"],
        "spec_status": spec["status"],
        "invalid_reply_policy": spec["invalid_reply_policy"],
        "summaries": summaries,
        "threshold_sensitivity": sensitivity,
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
        "",
        "This report applies mechanical gates only. A system cannot receive an overall pass until the manual evidence and reference-validation gates are labeled.",
        "",
        "## Component results",
        "",
        "| Model | Condition | Valid | Valid-reply deficit (95% range) | Strict deficit | Best-action share | Repeat agreement | Response gate | Beats fixed baseline | Numeric-use gate |",
        "|---|---|---:|---:|---:|---:|---:|---|---|---|",
    ]
    condition_names = spec["conditions"]
    ordered = sorted(
        result["summaries"],
        key=lambda x: (x["model_size_billions"] or 999, x["model_id"], x["condition"]),
    )
    for row in ordered:
        lines.append(
            "| {model} | {condition} | {valid}/{attempts} ({rate:.1%}) | {valid_deficit:.2f} ({lo:.2f} to {hi:.2f}) | {deficit:.2f} | "
            "{best:.1%} | {agreement:.1%} | {response} | {baseline} | {numeric} |".format(
                model=_short(row["model_id"]),
                condition=condition_names.get(row["condition"], row["condition"]),
                valid=row["valid"],
                attempts=row["attempts"],
                rate=row["valid_rate"],
                valid_deficit=row["mean_deficit_pp_valid"],
                lo=row["deficit_95_lo_pp"],
                hi=row["deficit_95_hi_pp"],
                deficit=row["mean_deficit_pp_strict"],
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
            "## Threshold sensitivity",
            "",
            "A blank result means no tested model passes both the response-reliability gate and the stated critical value.",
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

    lines.extend(["", "## Manual gates", ""])
    for gate in result["manual_gates"]:
        lines.append(f"- `{gate['gate']}`: **not evaluated** ({gate['reason']}).")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--calls", default=str(DEFAULT_CALLS))
    parser.add_argument("--key", default=str(DEFAULT_KEY))
    parser.add_argument("--spec", default=str(DEFAULT_SPEC))
    parser.add_argument("--json-out", default=str(DEFAULT_JSON))
    parser.add_argument("--markdown-out", default=str(DEFAULT_MARKDOWN))
    args = parser.parse_args()

    spec = load_spec(args.spec)
    result = evaluate(load_calls(args.calls), spec, load_games(args.key))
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
