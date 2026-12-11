"""Figure 2's numbers with every play counting the same.

    python paper_emc2/figure2_data.py           (writes results/emc2_figure2_data_449.csv; 100,000 resamples a row)
    python paper_emc2/figure2_data.py OUT.csv   (writes OUT.csv instead, as the test does)

Lu Zhu's checkpoint8/test-results-and-graphs/confidence_interval_analysis.py compares each small model's
Conditions B to E with Condition A on matched plays, and it gives each kind of play (close, between, clear)
one third of the weight. The paper counts every play the same, so this program repeats her method with
only that weight changed: each kind gets its share of the plays. Everything else is hers and is imported
from her file, unchanged: the matched plays of differences_analysis.csv, resampling within each kind of
play, the seed of each comparison, the basic bootstrap interval, the two-sided null-centered p-value with
its plus-one correction, and one Holm adjustment across all 40 comparisons. With the same seeds the
resampled plays are the very ones her program draws; only the averages differ. The file keeps her
one-third figures beside the new ones, so a reader can see what moved. It names each model by its model_id only:
a column whose name says "label" would read as hand labels to tests/test_nfl_hand_labels.py.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LU = REPO / "checkpoint8/test-results-and-graphs"
sys.path.insert(0, str(LU))
import confidence_interval_analysis as ci  # noqa: E402

SOURCE = LU / "plays_449" / "differences_analysis.csv"
ONE_THIRD = LU / "plays_449" / "confidence_interval_analysis.csv"
if len(sys.argv) > 2:
    sys.exit(__doc__)
OUT = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE.parent / "results" / "emc2_figure2_data_449.csv"
REPETITIONS = 100_000


def bootstrap(frame, comparison, repetitions, seed, batch_size=2000):
    """Lu Zhu's resampling within each kind of play, averaged over all resampled plays."""
    rng = np.random.default_rng(seed)
    strata = [frame.loc[frame["case_kind"].eq(kind), comparison].to_numpy() for kind in ci.CATEGORIES]
    plays = sum(len(stratum) for stratum in strata)
    estimates = np.empty(repetitions)
    for start in range(0, repetitions, batch_size):
        end = min(start + batch_size, repetitions)
        total = np.zeros(end - start)
        for stratum in strata:
            draws = rng.integers(0, len(stratum), size=(end - start, len(stratum)))
            total += stratum[draws].sum(axis=1)
        estimates[start:end] = total / plays
    return estimates


def main():
    data = pd.read_csv(SOURCE, encoding="utf-8-sig")
    assert not data.duplicated(["model_id", "model_label", "case_id"]).any()
    rows = []
    for (model_id, model_label), model in data.groupby(["model_id", "model_label"], sort=True):
        for comparison, (treatment, baseline) in ci.COMPARISONS.items():
            frame = model.loc[model[comparison].notna()]
            if frame.empty:
                continue
            assert frame["case_kind"].isin(ci.CATEGORIES).all()
            observed = float(frame[comparison].mean())
            baseline_mean = float(frame[f"{baseline}_loss_pp"].mean())
            treatment_mean = float(frame[f"{treatment}_loss_pp"].mean())
            assert np.isclose(observed, treatment_mean - baseline_mean, atol=1e-9)
            label = f"{ci.BASE_SEED}|{model_id}|{model_label}|{ci.LEGACY_COMPARISONS[comparison]}|play"
            seed = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little")
            samples = bootstrap(frame, comparison, REPETITIONS, seed)
            low, high = ci.basic_interval(samples, observed, ci.ALPHA)
            null = samples - observed
            tail = min(int((null <= observed).sum()), int((null >= observed).sum()))
            counts = frame["case_kind"].value_counts()
            rows.append({"model_id": model_id,
                         "model_parameters_billions": model["model_parameters_billions"].iloc[0],
                         "comparison": comparison, "matched_plays": len(frame),
                         **{f"n_{kind}": int(counts.get(kind, 0)) for kind in ci.CATEGORIES},
                         "baseline_mean_loss_pp": baseline_mean, "treatment_mean_loss_pp": treatment_mean,
                         "mean_difference_pp": observed, "ci95_lower_pp": low, "ci95_upper_pp": high,
                         "p_value_bootstrap": min(1.0, 2 * (tail + 1) / (REPETITIONS + 1)),
                         "bootstrap_seed": str(seed)})
            print(f"{len(rows)}: {model_id} {comparison}", flush=True)
    out = pd.DataFrame(rows)
    assert len(out) == 40
    out["p_value_holm"] = ci.holm(out["p_value_bootstrap"])
    out["significant_holm_0_05"] = out["p_value_holm"] < ci.ALPHA
    third = pd.read_csv(ONE_THIRD, encoding="utf-8-sig", dtype={"bootstrap_seed": str})
    third = third.set_index(["model_id", "comparison"])
    key = list(zip(out["model_id"], out["comparison"]))
    assert set(key) == set(third.index) and (third.loc[key, "bootstrap_seed"].to_numpy() == out["bootstrap_seed"]).all()
    assert (third.loc[key, "matched_plays"].to_numpy() == out["matched_plays"]).all()
    for column in ("mean_difference_pp", "ci95_lower_pp", "ci95_upper_pp", "p_value_holm"):
        out[f"one_third_{column}"] = third.loc[key, column].to_numpy()
    out.to_csv(OUT, index=False, float_format="%.12g")
    moved = (out["mean_difference_pp"] - out["one_third_mean_difference_pp"]).abs()
    flips = int((out["significant_holm_0_05"] != (out["one_third_p_value_holm"] < ci.ALPHA)).sum())
    print(f"wrote {OUT.name}: 40 rows; largest change in a difference {moved.max():.4f} points; "
          f"significance changes {flips}; significant {int(out['significant_holm_0_05'].sum())} of 40")


if __name__ == "__main__":
    main()
