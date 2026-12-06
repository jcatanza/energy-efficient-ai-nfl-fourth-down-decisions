# %% Cell 1: imports and data. Run from anywhere inside the repository.
from pathlib import Path
import argparse
import json
import sys
import numpy as np
import pandas as pd

ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "checkpoint7/nfl-fourth-down").is_dir())
STUDY = ROOT / "checkpoint7/nfl-fourth-down"
DATA_DIR = ROOT / "checkpoint8/test-results-and-graphs"
# PLAYS is 300 (the earlier plays) or 449 (study log entry 80). The 449 run reads and writes in
# plays_449/, so the 300-play files stay as they are. Run the script with --plays 449 for it.
sys.path.insert(0, str(DATA_DIR))
from scenario_labels import add_plays_option, results_folder

# parse_known_args: a notebook kernel adds arguments of its own.
PLAYS = add_plays_option(argparse.ArgumentParser(add_help=False)).parse_known_args()[0].plays

SOURCE_DIR = results_folder(DATA_DIR, PLAYS)
OUT = DATA_DIR / "position_bias" if PLAYS == 300 else SOURCE_DIR / "position_bias"
OUT.mkdir(exist_ok=True)
df = pd.read_csv(SOURCE_DIR / "model_performance.csv", encoding="utf-8-sig", low_memory=False)

def boolean(s):
    return s.astype(str).str.lower().eq("true")

data = df.loc[
    df["scenario"].isin(["A", "B", "C", "F", "Large Models Baseline 1", "Large Models Baseline 2"])
    & ~boolean(df["model_retired"])
    & ~df["run_file"].str.contains("usual_rerun", regex=False, na=False)
    & ~(df["model_id"].eq("qwen/qwen-2.5-7b-instruct")
        & df["run_file"].eq("trial_200.jsonl"))
].copy()
data["model"] = data["model_name"]
data.loc[data["run_file"].str.contains("colab_gemma4/", regex=False), "model"] += " [Colab 4-bit]"
data["failed"] = boolean(data["call_failed"])

# Read actual action sequences, never the alphabetically sorted actions_offered column.
orders = {}
play_sets = [("200 test plays", STUDY / "position"),
             ("100 between plays", STUDY / "cases_between")]
if PLAYS == 449:
    play_sets.append(("149 extra plays", STUDY / "cases_extra"))
SETS_NAMED = "both play sets" if PLAYS == 300 else "all three play sets"
for play_set, folder in play_sets:
    usual = STUDY / "cases_200/cases.json" if play_set == "200 test plays" else folder / "cases.json"
    paths = {"usual": usual, "reversed": folder / "cases_reordered.json",
             "rotation_2": folder / "cases_rotation2.json",
             "rotation_3": folder / "cases_rotation3.json"}
    for order, path in paths.items():
        for case in json.loads(path.read_text())["cases"]:
            orders[(play_set, case["case_id"], order)] = case["actions"]

data["ordered_actions"] = [orders[(r.play_set, r.case_id, r.action_order)]
                           for r in data.itertuples()]
data["n_actions"] = data["ordered_actions"].str.len()
data["best_first"] = [a[0] == best for a, best in
                      zip(data["ordered_actions"], data["nfl4th_best_action"])]
data["chose_first"] = [a[0] == choice for a, choice in
                       zip(data["ordered_actions"], data["model_decision"])]
data["correct"] = boolean(data["picked_best"]) & ~data["failed"]
KEY = ["model", "scenario", "case_id", "seed", "action_order"]
assert not data.duplicated(KEY).any(), "Choose one source run per matched condition first."

coverage = (data.groupby(["model", "scenario", "n_actions", "action_order"], as_index=False)
            .agg(plays=("case_id", "nunique"), calls=("case_id", "size"),
                 failure_rate=("failed", "mean")))
coverage.to_csv(OUT / "position_bias_coverage.csv", index=False)
print(f"{data.case_id.nunique()} distinct plays available before matching (maximum {PLAYS}).")
print("Coverage (missing orders are not evidence of no bias):")
print(coverage.to_string(index=False))

# %% Cell 2: matched first-position effects, holding play and action fixed.
# Two options: usual + reversed. Three options: the three cyclic rotations.
# Each action occupies first position exactly once. Extra three-option reversals
# are kept for the descriptive order comparison below, not overweighted here.
REQUIRED = {2: {"usual", "reversed"},
            3: {"usual", "rotation_2", "rotation_3"}}
effects = []
for (model, scenario, case, seed), group in data.groupby(["model", "scenario", "case_id", "seed"]):
    n = int(group["n_actions"].iloc[0])
    group = group.loc[group["action_order"].isin(REQUIRED[n])]
    if set(group["action_order"]) != REQUIRED[n] or group["failed"].any():
        continue  # Same seed must have valid decisions in every required order.
    best = group["nfl4th_best_action"].iloc[0]
    lifts = {}
    for action in group["ordered_actions"].iloc[0]:
        first = group["ordered_actions"].map(lambda a: a[0] == action)
        picked = group["model_decision"].eq(action).astype(float)
        lifts[action] = picked[first].mean() - picked[~first].mean()
    effects.append({"model": model, "scenario": scenario, "case_id": case,
                    "game_id": group["game_id"].iloc[0], "seed": seed,
                    "n_actions": n, "case_kind": group["case_kind"].iloc[0],
                    "first_position_lift": np.mean(list(lifts.values())),
                    "best_action_lift": lifts[best],
                    "nonbest_action_lift": np.mean([v for a, v in lifts.items() if a != best])})

if not effects:
    raise ValueError("No complete matched valid order sets are available.")
METRICS = ["first_position_lift", "best_action_lift", "nonbest_action_lift"]
effect_calls = pd.DataFrame(effects)
# Seeds are repetitions, not independent plays. Every retained play gets equal weight.
per_play = (effect_calls.groupby(["model", "scenario", "n_actions", "case_id", "game_id"], as_index=False)
            [METRICS].mean())
per_play.to_csv(OUT / "position_bias_per_play.csv", index=False)

# Whole-game bootstrap: jointly resample all plays from each game.
# The p-value is an approximate, two-sided, null-centered cluster-bootstrap test.
# It is not an exact randomization test; order-run timing/provider changes may confound it.
B = 10000
rng = np.random.default_rng(20261116)
results = []
# Preserve the historical bootstrap order; only reporting labels change.
groups = sorted(per_play.groupby(["model", "scenario", "n_actions"]),
                key=lambda item: (item[0][1] == "C", item[0][0],
                    {"A": "B", "B": "C", "F": "D", "C": "G"}[item[0][1]], item[0][2]))
for (model, scenario, n), group in groups:
    game_stats = group.groupby("game_id")[METRICS].agg(["sum", "count"])
    sums = np.column_stack([game_stats[(m, "sum")].to_numpy() for m in METRICS])
    counts = game_stats[(METRICS[0], "count")].to_numpy()
    estimate = group[METRICS].mean().to_numpy()
    draws = rng.integers(0, len(counts), size=(B, len(counts)))
    boot = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)[:, None]
    lower, upper = np.quantile(boot, [0.025, 0.975], axis=0)
    p = (1 + (np.abs(boot[:, 0] - estimate[0]) >= abs(estimate[0]) - 1e-12).sum()) / (B + 1)
    row = {"model": model, "scenario": scenario, "n_actions": n,
           "matched_plays": len(group), "games": len(counts), "p_approx": p}
    for j, metric in enumerate(METRICS):
        row.update({metric: 100 * estimate[j], metric + "_low": 100 * lower[j],
                    metric + "_high": 100 * upper[j]})
    results.append(row)

summary = pd.DataFrame(results)
# Test C is the later experiment. Preserve the original test families.
summary["test_family"] = np.where(summary["scenario"].eq("C"), "Test C", "Tests A, B, F")
summary["p_holm_approx"] = np.nan
for family, group in summary.groupby("test_family"):
    idx = np.argsort(group["p_approx"].to_numpy())
    p_sorted = group["p_approx"].to_numpy()[idx]
    adjusted = np.minimum(1, np.maximum.accumulate(p_sorted * np.arange(len(idx), 0, -1)))
    summary.loc[group.index[idx], "p_holm_approx"] = adjusted
summary["first_position_bias_supported"] = (
    summary["first_position_lift"].gt(0) & summary["p_holm_approx"].lt(0.05))
summary.to_csv(OUT / "position_bias.csv", index=False)
print("\nMatched effects in percentage points; positive means more selections when first:")
print(summary.round(4).to_string(index=False))
print("\nCoverage exclusions (including models with no reordered runs) are in position_bias_coverage.csv.")

# %% Cell 3: main graph. Each confidence interval resamples whole games.
import matplotlib.pyplot as plt

titles = {"first_position_lift": "All actions: first-position lift",
          "best_action_lift": "nfl4th-best action: first vs later",
          "nonbest_action_lift": "Suboptimal actions: first vs later"}
for n in sorted(summary["n_actions"].unique()):
    panel = summary.loc[summary["n_actions"].eq(n)].sort_values(["scenario", "model"])
    labels = panel["scenario"] + " | " + panel["model"] + " (n=" + panel["matched_plays"].astype(str) + ")"
    fig, axes = plt.subplots(1, 3, figsize=(20, max(5, len(panel) * .38)), sharey=True)
    y = np.arange(len(panel))
    for ax, metric in zip(axes, METRICS):
        # Draw intervals directly (bootstrap percentile intervals can exclude their point estimate).
        ax.hlines(y, panel[metric + "_low"], panel[metric + "_high"], color="#4C78A8")
        ax.scatter(panel[metric], y, color="#4C78A8", s=25, zorder=3)
        ax.axvline(0, color="black", linewidth=1, linestyle="--")
        ax.set_title(titles[metric])
        ax.set_xlabel("Selection-rate difference (percentage points)")
        ax.grid(axis="x", alpha=.2)
    axes[0].set_yticks(y, labels)
    axes[0].invert_yaxis()
    fig.suptitle(f"{n}-option plays: matched position effects across {SETS_NAMED}\n"
                 "95% pointwise game-bootstrap intervals; Holm-adjusted approximate tests in table")
    fig.tight_layout()
    fig.savefig(OUT / f"position_bias_{n}_options.png", dpi=160, bbox_inches="tight")
    plt.show()

# %% Cell 4: compare all available order types on the SAME plays and seeds.
# For three options include reversed only when this model/scenario has reversed data.
# Then require all four orders for that panel; coverage may be smaller than the main test.
order_rows = []
for (model, scenario, n), group in data.groupby(["model", "scenario", "n_actions"]):
    need = set(REQUIRED[n])
    if n == 3 and group["action_order"].eq("reversed").any():
        need.add("reversed")
    for (case, seed), matched in group.groupby(["case_id", "seed"]):
        matched = matched.loc[matched["action_order"].isin(need)]
        if set(matched["action_order"]) != need or matched["failed"].any():
            continue
        for r in matched.itertuples():
            order_rows.append({"model": model, "scenario": scenario, "n_actions": n,
                               "case_id": case, "seed": seed, "action_order": r.action_order,
                               "accuracy": float(r.correct),
                               "loss_pp": r.strict_decision_loss_pp})
order_calls = pd.DataFrame(order_rows)
order_plays = order_calls.groupby(["model", "scenario", "n_actions", "case_id", "action_order"], as_index=False)[["accuracy", "loss_pp"]].mean()
order_summary = order_plays.groupby(["model", "scenario", "n_actions", "action_order"], as_index=False).agg(
    accuracy=("accuracy", "mean"), loss_pp=("loss_pp", "mean"), plays=("case_id", "nunique"))
order_summary["accuracy_pct"] = 100 * order_summary["accuracy"]
order_summary.to_csv(OUT / "position_bias_order_comparison.csv", index=False)

for (scenario, n), panel in order_summary.groupby(["scenario", "n_actions"]):
    present = [o for o in ["usual", "reversed", "rotation_2", "rotation_3"] if o in panel.action_order.values]
    models = sorted(panel.model.unique())
    fig, axes = plt.subplots(1, 2, figsize=(17, max(4, len(models) * .55)))
    for ax, value, title in zip(axes, ["accuracy_pct", "loss_pp"],
                              ["Agreement with nfl4th (%) — higher is better", "Win-probability loss (pp) — lower is better"]):
        values = panel.pivot(index="model", columns="action_order", values=value).reindex(index=models, columns=present)
        values.plot.barh(ax=ax, width=.8)
        ax.set_title(title)
        ax.set_ylabel("")
        ax.grid(axis="x", alpha=.2)
    counts = panel.groupby("model")["plays"].first()
    fig.suptitle(f"Test {scenario}, {n} options: matched order comparison\n"
                 f"Matched plays per model: {counts.min()}–{counts.max()} (descriptive; valid complete sets only)")
    fig.tight_layout()
    fig.savefig(OUT / f"position_bias_orders_{scenario}_{n}.png", dpi=160, bbox_inches="tight")
    plt.show()
