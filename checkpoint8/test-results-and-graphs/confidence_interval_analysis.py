"""Fixed-category-mix paired bootstrap intervals and Holm-adjusted inference."""

from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd

from scenario_labels import NEW_TO_LEGACY as LEGACY_TESTS, add_plays_option, results_folder

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "differences_analysis.csv"
OUTPUT = HERE / "confidence_interval_analysis.csv"
CATEGORIES = ("close", "between", "clear")
TESTS = ("A", "B", "C", "D", "E")
COMPARISONS = {f"{test}-A": (test, "A") for test in TESTS if test != "A"}
LEGACY_COMPARISONS = {name: f"{LEGACY_TESTS[t]}-{LEGACY_TESTS[b]}"
                      for name, (t, b) in COMPARISONS.items()}
ALPHA = 0.05
BASE_SEED = 20261118


def fixed_mix_mean(frame, column):
    means = frame.groupby("case_kind")[column].mean().reindex(CATEGORIES)
    if means.isna().any():
        raise ValueError("Each matched comparison must include all three play categories")
    return float(means.mean())


def bootstrap(frame, comparison, repetitions, seed, batch_size=2000):
    """Resample matched plays within categories and average with equal category weights."""
    rng = np.random.default_rng(seed)
    strata = [frame.loc[frame["case_kind"].eq(category), comparison].to_numpy()
              for category in CATEGORIES]
    estimates = np.empty(repetitions)
    for start in range(0, repetitions, batch_size):
        end = min(start + batch_size, repetitions)
        values = np.zeros(end - start)
        for stratum in strata:
            draws = rng.integers(0, len(stratum), size=(len(values), len(stratum)))
            values += stratum[draws].mean(axis=1) / len(CATEGORIES)
        estimates[start:end] = values
    return estimates


def basic_interval(estimates, observed, alpha):
    low_q, high_q = np.quantile(estimates, [alpha / 2, 1 - alpha / 2])
    return float(2 * observed - high_q), float(2 * observed - low_q)


def holm(p_values):
    p_values = np.asarray(p_values, dtype=float)
    order = np.argsort(p_values, kind="stable")
    adjusted_sorted = np.minimum(1, np.maximum.accumulate(
        p_values[order] * np.arange(len(order), 0, -1)))
    adjusted = np.empty_like(p_values)
    adjusted[order] = adjusted_sorted
    return adjusted


def build(repetitions=100000, plays=300):
    folder = results_folder(HERE, plays)
    output_path = folder / OUTPUT.name
    if repetitions < 10000:
        raise ValueError("Use at least 10,000 resamples")
    data = pd.read_csv(folder / SOURCE.name, encoding="utf-8-sig")
    assert not data.duplicated(["model_id", "model_label", "case_id"]).any()
    groups = list(data.groupby(["model_id", "model_label"], sort=True))
    # One family across models and the four comparisons against Test A.
    family_size = sum(int(model[c].notna().any()) for _, model in groups for c in COMPARISONS)
    planned_family_size = len(groups) * len(COMPARISONS)
    skipped = []
    rows = []
    for (model_id, model_label), model in groups:
        for comparison, (treatment, baseline) in COMPARISONS.items():
            frame = model.loc[model[comparison].notna()].copy()
            if frame.empty:
                skipped.append({"model": model_label, "comparison": comparison,
                                "reason": "No usable matched scenario pair"})
                continue
            assert frame["case_kind"].isin(CATEGORIES).all()
            observed = fixed_mix_mean(frame, comparison)
            baseline_mean = fixed_mix_mean(frame, f"{baseline}_loss_pp")
            treatment_mean = fixed_mix_mean(frame, f"{treatment}_loss_pp")
            assert np.isclose(observed, treatment_mean - baseline_mean, atol=1e-9)
            counts = frame["case_kind"].value_counts()
            label = f"{BASE_SEED}|{model_id}|{model_label}|{LEGACY_COMPARISONS[comparison]}|play"
            seed = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little")
            samples = bootstrap(frame, comparison, repetitions, seed)
            ci_low, ci_high = basic_interval(samples, observed, ALPHA)
            simultaneous_low, simultaneous_high = basic_interval(samples, observed, ALPHA / family_size)
            # Null-centered empirical bootstrap: H0 is fixed-mix mean difference = 0.
            # Plus-one correction retains Monte Carlo resolution and never returns p=0.
            null_statistics = samples - observed
            tail = min(int((null_statistics <= observed).sum()),
                       int((null_statistics >= observed).sum()))
            p_value = min(1.0, 2 * (tail + 1) / (repetitions + 1))
            rows.append({
                "model_id": model_id, "model_label": model_label,
                "model_parameters_billions": model["model_parameters_billions"].iloc[0],
                "comparison": comparison, "resampling_level": "play",
                "legacy_comparison": LEGACY_COMPARISONS[comparison],
                "matched_plays": len(frame), "matched_games": frame["game_id"].nunique(),
                **{f"n_{c}": int(counts.get(c, 0)) for c in CATEGORIES},
                **{f"weight_{c}": 1 / 3 for c in CATEGORIES},
                "baseline_mean_loss_pp": baseline_mean,
                "treatment_mean_loss_pp": treatment_mean,
                "mean_difference_pp": observed,
                "bootstrap_standard_error_pp": float(samples.std(ddof=1)),
                "ci95_lower_pp": ci_low, "ci95_upper_pp": ci_high,
                "ci_method": "basic bootstrap; pointwise 95%",
                "p_value_bootstrap": p_value, "bootstrap_null_tail_count": tail,
                "p_value_method": "two-sided null-centered bootstrap; plus-one Monte Carlo correction",
                "simultaneous_ci_lower_pp": simultaneous_low,
                "simultaneous_ci_upper_pp": simultaneous_high,
                "simultaneous_ci_method": "Bonferroni basic bootstrap; nominal 95% familywise",
                "simultaneous_individual_confidence": 1 - ALPHA / family_size,
                "holm_family_size": family_size,
                "planned_result_slots": planned_family_size,
                "holm_family": "all available comparisons against Test A using play-level resampling",
                "resamples_used": repetitions, "bootstrap_seed": str(seed),
                "resamples_attempted": repetitions, "resamples_discarded": 0,
                "min_resampled_plays": len(frame), "max_resampled_plays": len(frame),
            })
            print(f"{len(rows)}/{family_size}: {model_label} {comparison}", flush=True)
    output = pd.DataFrame(rows)
    assert len(output) == family_size
    output["p_value_holm"] = holm(output["p_value_bootstrap"])
    output["significant_holm_0_05"] = output["p_value_holm"] < ALPHA
    output["direction"] = np.where(output["mean_difference_pp"] < 0, "lower loss in treatment",
                                   np.where(output["mean_difference_pp"] > 0, "higher loss in treatment", "equal"))
    assert output["p_value_holm"].ge(output["p_value_bootstrap"] - 1e-14).all()
    assert (output["simultaneous_ci_lower_pp"] <= output["ci95_lower_pp"]).all()
    assert (output["simultaneous_ci_upper_pp"] >= output["ci95_upper_pp"]).all()
    assert not output.duplicated(["model_id", "model_label", "comparison"]).any()
    temporary = output_path.with_suffix(".csv.tmp")
    output.to_csv(temporary, index=False, encoding="utf-8-sig", float_format="%.12g")
    restored = pd.read_csv(temporary, encoding="utf-8-sig", dtype={"bootstrap_seed": str})
    assert len(restored) == family_size
    assert np.allclose(restored["p_value_holm"], output["p_value_holm"])
    temporary.replace(output_path)
    print(json.dumps({"output": str(output_path), "rows": len(output), "resamples_per_row": repetitions,
                      "holm_family_size": family_size,
                      "unavailable_model_comparisons": skipped,
                      "significant": int(output["significant_holm_0_05"].sum())}, indent=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resamples", type=int, default=100000)
    arguments = add_plays_option(parser).parse_args()
    build(arguments.resamples, arguments.plays)
