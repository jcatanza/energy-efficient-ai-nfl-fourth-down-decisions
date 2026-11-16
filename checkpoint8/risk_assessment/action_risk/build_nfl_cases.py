"""Export the existing 200 NFL cases without changing checkpoint7 sources.

main() takes another key, case file and output, so the same calculation can serve the 100
between plays (checkpoint7/nfl-fourth-down/system_g/build_g_inputs.py); its defaults are the 200.

Run: python3 checkpoint8/risk_assessment/action_risk/build_nfl_cases.py
Uses frozen pretrained EP/action models locally; see requirements-ep-prototype.txt.
No network, R, or training is needed.
"""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
STUDY = REPO_ROOT / "checkpoint7" / "nfl-fourth-down"
KEY = STUDY / "cases_200" / "key.json"
CASES = STUDY / "cases_200" / "cases.json"
COMPONENTS = STUDY / "cases" / "components_2026.csv"
OUT = HERE.parent / "nfl_fourth_down_cases.csv"
ACTIONS = {"try_for_first_down": "go", "field_goal": "fg", "punt": "punt"}


def build_rows(key=KEY, cases_file=CASES, expected=200):
    keys = json.loads(key.read_text())["cases"]
    cases = json.loads(cases_file.read_text())["cases"]
    by_id = {c["case_id"]: c for c in cases}
    with COMPONENTS.open(newline="") as stream:
        components = list(csv.DictReader(stream))
    by_play = {(r["game_id"], int(r["play_id"])): r for r in components}
    assert len(by_play) == len(components), "Duplicate component play identifiers"
    assert len(keys) == len(cases) == len(by_id) == expected
    assert {k["case_id"] for k in keys} == set(by_id)
    seen = set()
    rows = []
    for k in keys:
        identity = (k["game_id"], k["play_id"])
        assert identity not in seen, "Duplicate case play identifiers"
        seen.add(identity)
        comp = by_play[identity]
        actions = by_id[k["case_id"]]["actions"]
        assert set(actions) == set(k["win_probability"])
        state = k["state"]
        row = {name: k[name] for name in ("case_id", "game_id", "play_id")}
        row.update(season=int(k["game_id"][:4]), down=4, **state)
        row["half_seconds_remaining"] = state["quarter_seconds"] + (900 if state["quarter"] in (1, 3) else 0)
        row["game_seconds_remaining"] = (4 - state["quarter"]) * 900 + state["quarter_seconds"]
        minutes, seconds = divmod(state["quarter_seconds"], 60)
        ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}[state["quarter"]]
        row["time_remaining"] = f"{minutes}:{seconds:02d} left in the {ordinal} quarter"
        row["available_actions"] = "|".join(actions)
        row.update({name: k[name] for name in ("kind", "stratum", "best_action", "gap_pp", "coach_action", "recomputed_gap_pp")})
        for action, prefix in ACTIONS.items():
            available = action in actions
            row[f"{prefix}_available"] = int(available)
            row[f"{prefix}_wp"] = k["win_probability"].get(action, "")
            row[f"{prefix}_wp_recomputed"] = k["recomputed_win_probability"].get(action, "")
            if available:
                assert round(float(comp[f"{prefix}_wp"]), 6) == row[f"{prefix}_wp_recomputed"]
            row[f"{prefix}_ep"] = ""
            row[f"{prefix}_ep_status"] = "not_available_in_local_sources" if available else "action_unavailable"
        for name in ("first_down_prob", "fg_make_prob"):
            assert round(float(comp[name]), 6) == k[name]
            row[name] = comp[name]  # Preserve precision of frozen CSV, rather than rounded key.
        row["punt_success_prob"] = ""
        row["punt_success_prob_status"] = "not_defined_in_source" if "punt" in actions else "action_unavailable"
        rows.append(row)
    for row in rows:
        for name, value in row.items():
            if (name.endswith("_wp") or name.endswith("_wp_recomputed") or name in ("first_down_prob", "fg_make_prob")) and value != "":
                assert 0 <= float(value) <= 1, (row["case_id"], name)
        offered = [a for a, prefix in ACTIONS.items() if row[f"{prefix}_available"]]
        assert row["best_action"] == max(offered, key=lambda a: row[f"{ACTIONS[a]}_wp"])
    return rows


def main(key=KEY, cases_file=CASES, out=OUT, expected=200):
    rows = build_rows(key, cases_file, expected)
    try:
        from . import ep_prototype as ep
    except ImportError:
        import ep_prototype as ep

    # Convert only for calculation; preserve original cell representations when
    # writing so frozen probabilities and reference labels are not reformatted.
    features, validation = ep.calculate_cases(ep.pd.DataFrame(rows))
    by_id = features.set_index("case_id").to_dict("index")
    if len(by_id) != len(rows):
        raise ValueError("Feature case count mismatch")
    for row in rows:
        result = by_id[row["case_id"]]
        for field, value in result.items():
            if field in ("game_id", "play_id"):
                if value != row[field]:
                    raise ValueError("Feature identifiers differ")
                continue
            if field == "play_type":
                field = "ep_validation_play_type"
            if field in row and field not in ("go_ep", "fg_ep", "punt_ep"):
                raise ValueError(f"Unexpected overwrite: {field}")
            row[field] = "" if ep.pd.isna(value) else value
        for prefix in ("go", "fg", "punt"):
            available = bool(row[f"{prefix}_available"])
            row[f"{prefix}_ep_status"] = "calculated_pretrained_next_score_v0.1" if available else "action_unavailable"
            if available and row[f"{prefix}_ep"] == "":
                raise ValueError("Available action has missing EP")
            if not available and row[f"{prefix}_ep"] != "":
                raise ValueError("Unavailable action has EP")
    # Validate everything before replacing the CSV.
    for row in rows:
        for prefix in ("go", "fg", "punt"):
            if row[f"{prefix}_available"]:
                if not -7 <= row[f"{prefix}_ep"] <= 7:
                    raise ValueError("EP outside scoring-value bounds")
    with out.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    metadata = {
        "rows": len(rows),
        "probability_scale": "0 to 1",
        "columns": len(rows[0]),
        "expected_points": "Pretrained-model probability-weighted next-score EP, original possessing team's perspective; provisional specification v0.1 in EP_SPEC.md.",
        "validation": validation,
        "xgboost_version": ep.xgb.__version__,
        "sources": {str(p.relative_to(REPO_ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (key, cases_file, COMPONENTS, ep.SOURCE / "play_by_play_2026.parquet", ep.SOURCE / "ep_model.rda", ep.SOURCE / "fd_model.rds", ep.SOURCE / "punt_data.rds")},
        "implementation_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__), HERE / "ep_prototype.py", HERE / "EP_SPEC.md")},
        "csv_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
    }
    out.with_suffix(".meta.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Wrote {len(rows)} cases and {len(rows[0])} columns to {out}")


if __name__ == "__main__":
    main()
