"""Aggregate valid replies to position-balanced per-play scenario differences."""

from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd

from scenario_labels import add_plays_option, results_folder

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "model_performance.csv"
OUTPUT = HERE / "differences_analysis.csv"
SCENARIOS = ("A", "B", "C", "D", "E")
COMPARISONS = {f"{test}-A": (test, "A") for test in SCENARIOS if test != "A"}
REQUIRED = {2: {"usual", "reversed"}, 3: {"usual", "rotation_2", "rotation_3"}}


def boolean(series):
    return series.astype(str).str.lower().eq("true")


def build(plays=300):
    folder = results_folder(HERE, plays)
    output_path = folder / OUTPUT.name
    data = pd.read_csv(folder / SOURCE.name, encoding="utf-8-sig", low_memory=False)
    keep = (
        data["scenario"].isin(SCENARIOS)
        & ~boolean(data["model_retired"])
        & ~data["run_file"].str.contains("usual_rerun", regex=False, na=False)
        & ~(data["model_id"].eq("qwen/qwen-2.5-7b-instruct")
            & data["run_file"].eq("trial_200.jsonl"))
    )
    data = data.loc[keep].copy()
    data["model_label"] = data["model_name"]
    colab = data["run_file"].str.contains("colab_gemma4/", regex=False)
    data.loc[colab, "model_label"] += " [Colab 4-bit]"
    data["n_actions"] = data["actions_offered"].str.split(" / ").str.len()
    assert data["n_actions"].isin(REQUIRED).all()
    data = data.loc[[order in REQUIRED[n] for order, n in
                     zip(data["action_order"], data["n_actions"])]].copy()
    data["invalid"] = boolean(data["call_failed"])
    data["decision_loss_pp"] = pd.to_numeric(data["decision_loss_pp"], errors="coerce")
    key = ["model_id", "model_label", "play_set", "case_id"]
    assert not data.duplicated(key + ["scenario", "action_order", "seed"]).any()
    valid = data.loc[~data["invalid"]].copy()
    assert valid["decision_loss_pp"].notna().all()
    assert boolean(valid["decision_valid"]).all()

    # Average repetitions first: orders with more valid replies get no extra weight.
    order_scores = valid.groupby(key + ["scenario", "action_order"], as_index=False).agg(
        mean_loss_pp=("decision_loss_pp", "mean"), valid_calls=("case_id", "size"))
    scenario_scores = order_scores.groupby(key + ["scenario"], as_index=False).agg(
        loss_pp=("mean_loss_pp", "mean"), valid_orders=("action_order", "nunique"))
    metadata_fields = ["game_id", "play_id", "case_kind", "case_stratum", "n_actions",
                       "model_name", "model_parameters_billions", "model_active_parameters_billions",
                       "open_weights", "nfl4th_best_action", "nfl4th_best_win_probability"]
    # Each key must describe exactly one case/model configuration.
    assert data.groupby(key)[metadata_fields].nunique(dropna=False).le(1).all().all()
    metadata = data[key + metadata_fields].drop_duplicates(key)
    scenario_scores = scenario_scores.merge(metadata[key + ["n_actions"]], on=key, validate="many_to_one")
    scenario_scores["complete"] = scenario_scores["valid_orders"].eq(scenario_scores["n_actions"])
    scenario_scores.loc[~scenario_scores["complete"], "loss_pp"] = np.nan

    output = metadata.copy()
    counts = data.groupby(key + ["scenario"], as_index=False).agg(
        total_calls=("case_id", "size"), invalid_calls=("invalid", "sum"))
    counts["valid_calls"] = counts["total_calls"] - counts["invalid_calls"]
    for scenario in SCENARIOS:
        scores = scenario_scores.loc[scenario_scores["scenario"].eq(scenario),
                                     key + ["loss_pp", "valid_orders", "complete"]]
        scores = scores.rename(columns={c: f"{scenario}_{c}" for c in ["loss_pp", "valid_orders", "complete"]})
        output = output.merge(scores, on=key, how="left", validate="one_to_one")
        subset = counts.loc[counts["scenario"].eq(scenario), key + ["total_calls", "valid_calls", "invalid_calls"]]
        subset = subset.rename(columns={c: f"{scenario}_{c}" for c in ["total_calls", "valid_calls", "invalid_calls"]})
        output = output.merge(subset, on=key, how="left", validate="one_to_one")
        for column in ["valid_orders", "total_calls", "valid_calls", "invalid_calls"]:
            output[f"{scenario}_{column}"] = output[f"{scenario}_{column}"].fillna(0).astype(int)
        output[f"{scenario}_complete"] = output[f"{scenario}_loss_pp"].notna()

    # Drop configurations without any complete position-balanced scenario (e.g. Gemma
    # Colab's usual-only run). Do not require all scenarios: retain independently usable pairs.
    excluded = int(output[[f"{s}_loss_pp" for s in SCENARIOS]].isna().all(axis=1).sum())
    output = output.loc[output[[f"{s}_loss_pp" for s in SCENARIOS]].notna().any(axis=1)].copy()
    for comparison, (treatment, baseline) in COMPARISONS.items():
        output[comparison] = output[f"{treatment}_loss_pp"] - output[f"{baseline}_loss_pp"]
        expected_valid = output[f"{treatment}_complete"] & output[f"{baseline}_complete"]
        assert output[comparison].notna().equals(expected_valid)
    output = output.sort_values(["model_parameters_billions", "model_label", "case_id"],
                                ascending=[False, True, True], na_position="last")
    assert not output.duplicated(key).any()
    temporary = output_path.with_suffix(".csv.tmp")
    output.to_csv(temporary, index=False, encoding="utf-8-sig", na_rep="", float_format="%.12g")
    restored = pd.read_csv(temporary, encoding="utf-8-sig")
    assert len(restored) == len(output)
    for column in COMPARISONS:
        assert np.allclose(restored[column], output[column], equal_nan=True)
    temporary.replace(output_path)
    print(json.dumps({"output": str(output_path), "model_play_rows": len(output),
                      "models": output["model_label"].nunique(), "columns": len(output.columns),
                      "valid_differences": {c: int(output[c].notna().sum()) for c in COMPARISONS},
                      "excluded_without_balanced_scores": excluded}, indent=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    build(add_plays_option(parser).parse_args().plays)
