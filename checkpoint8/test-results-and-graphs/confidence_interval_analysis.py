"""Fixed-category-mix paired bootstrap intervals and Holm-adjusted inference."""

from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "differences_analysis.csv"
OUTPUT = HERE / "confidence_interval_analysis.csv"
CATEGORIES = ("close", "between", "clear")
TESTS = ("A", "B", "C", "D", "E")
COMPARISONS = {f"{test}-A": (test, "A") for test in TESTS if test != "A"}
LEGACY_TESTS = {"A": "B", "B": "C", "C": "G", "D": "B+H", "E": "C+H"}
LEGACY_COMPARISONS = {name: f"{LEGACY_TESTS[t]}-{LEGACY_TESTS[b]}"
                      for name, (t, b) in COMPARISONS.items()}
ALPHA = 0.05
BASE_SEED = 20261118


def fixed_mix_mean(frame, column):
    means = frame.groupby("case_kind")[column].mean().reindex(CATEGORIES)
    if means.isna().any():
        raise ValueError("Each matched comparison must include all three play categories")
    return float(means.mean())


def bootstrap(frame, comparison, method, repetitions, seed, batch_size=2000):
    """Return estimates and sampling diagnostics; category weights always remain 1/3."""
    rng = np.random.default_rng(seed)
    estimates = np.empty(repetitions)
    offset = discarded = attempted = 0
    min_plays = np.inf
    max_plays = 0
    if method == "game":
        games, codes = np.unique(frame["game_id"].to_numpy(), return_inverse=True)
        sums = np.zeros((len(games), 3))
        counts = np.zeros((len(games), 3), dtype=int)
        category_codes = pd.Categorical(frame["case_kind"], categories=CATEGORIES).codes
        np.add.at(sums, (codes, category_codes), frame[comparison].to_numpy())
        np.add.at(counts, (codes, category_codes), 1)
    elif method == "play":
        strata = [frame.loc[frame["case_kind"].eq(c), comparison].to_numpy() for c in CATEGORIES]
    else:
        raise ValueError(method)
    while offset < repetitions:
        batch = min(batch_size, repetitions - offset)
        attempted += batch
        if method == "game":
            # Draw the original number of distinct games, with replacement.
            # The same game draw controls all categories, preserving game clusters.
            draws = rng.integers(0, len(games), size=(batch, len(games)))
            resampled_counts = counts[draws].sum(axis=1)
            resampled_sums = sums[draws].sum(axis=1)
            usable = (resampled_counts > 0).all(axis=1)
            discarded += int((~usable).sum())
            resampled_counts = resampled_counts[usable]
            values = (resampled_sums[usable] / resampled_counts).mean(axis=1)
            sizes = resampled_counts.sum(axis=1)
        else:
            # Draw the matched sample size separately WITHIN each category.
            # This retains exact category counts; averaging the means fixes weights at 1/3.
            values = np.zeros(batch)
            for stratum in strata:
                draws = rng.integers(0, len(stratum), size=(batch, len(stratum)))
                values += stratum[draws].mean(axis=1) / 3
            sizes = np.full(batch, len(frame))
        accepted = len(values)
        if accepted:
            estimates[offset:offset + accepted] = values
            offset += accepted
            min_plays = min(min_plays, int(sizes.min()))
            max_plays = max(max_plays, int(sizes.max()))
        if attempted > repetitions * 100:
            raise RuntimeError("Too many game draws omit a category")
    return estimates, {"resamples_attempted": attempted, "resamples_discarded": discarded,
                       "min_resampled_plays": int(min_plays), "max_resampled_plays": int(max_plays)}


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


def build(repetitions=100000):
    if repetitions < 10000:
        raise ValueError("Use at least 10,000 resamples")
    data = pd.read_csv(SOURCE, encoding="utf-8-sig")
    assert not data.duplicated(["model_id", "model_label", "case_id"]).any()
    groups = list(data.groupby(["model_id", "model_label"], sort=True))
    # One family across models, comparisons AND methods: no choosing the more favorable method.
    eligible_pairs = sum(int(model[c].notna().any()) for _, model in groups for c in COMPARISONS)
    family_size = eligible_pairs * 2
    planned_family_size = len(groups) * len(COMPARISONS) * 2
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
            assert frame["game_id"].notna().all()
            observed = fixed_mix_mean(frame, comparison)
            baseline_mean = fixed_mix_mean(frame, f"{baseline}_loss_pp")
            treatment_mean = fixed_mix_mean(frame, f"{treatment}_loss_pp")
            assert np.isclose(observed, treatment_mean - baseline_mean, atol=1e-9)
            counts = frame["case_kind"].value_counts()
            for method in ("game", "play"):
                label = f"{BASE_SEED}|{model_id}|{model_label}|{LEGACY_COMPARISONS[comparison]}|{method}"
                seed = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little")
                samples, diagnostics = bootstrap(frame, comparison, method, repetitions, seed)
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
                    "comparison": comparison, "resampling_level": method,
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
                    "holm_family": "all available comparisons against Test A x both resampling methods",
                    "resamples_used": repetitions, "bootstrap_seed": str(seed),
                    **diagnostics,
                })
                print(f"{len(rows)}/{family_size}: {model_label} {comparison} {method}", flush=True)
    output = pd.DataFrame(rows)
    assert len(output) == family_size
    output["p_value_holm"] = holm(output["p_value_bootstrap"])
    output["significant_holm_0_05"] = output["p_value_holm"] < ALPHA
    output["direction"] = np.where(output["mean_difference_pp"] < 0, "lower loss in treatment",
                                   np.where(output["mean_difference_pp"] > 0, "higher loss in treatment", "equal"))
    assert output["p_value_holm"].ge(output["p_value_bootstrap"] - 1e-14).all()
    assert (output["simultaneous_ci_lower_pp"] <= output["ci95_lower_pp"]).all()
    assert (output["simultaneous_ci_upper_pp"] >= output["ci95_upper_pp"]).all()
    for _, group in output.groupby(["model_id", "comparison"]):
        assert group["mean_difference_pp"].nunique() == 1
    temporary = OUTPUT.with_suffix(".csv.tmp")
    output.to_csv(temporary, index=False, encoding="utf-8-sig", float_format="%.12g")
    restored = pd.read_csv(temporary, encoding="utf-8-sig", dtype={"bootstrap_seed": str})
    assert len(restored) == family_size
    assert np.allclose(restored["p_value_holm"], output["p_value_holm"])
    temporary.replace(OUTPUT)
    print(json.dumps({"output": str(OUTPUT), "rows": len(output), "resamples_per_row": repetitions,
                      "holm_family_size": family_size,
                      "unavailable_model_comparisons": skipped,
                      "significant_by_method": output.groupby("resampling_level")["significant_holm_0_05"].sum().to_dict()}, indent=2))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resamples", type=int, default=100000)
    build(parser.parse_args().resamples)
