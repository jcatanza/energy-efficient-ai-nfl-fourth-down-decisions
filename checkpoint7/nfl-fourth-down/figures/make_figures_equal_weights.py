"""Draw Figures 4 and 5 from the paper's equal-weight figures, into figures/*.png.

  fig4_size_equal_weights.png   win probability given up against model size;
  fig5_cost_equal_weights.png   win probability given up against cost per 1,000 decisions.

They are Figures 4 and 5 of figures/make_figures_table4.py, drawn by its own code, with two
changes (study log entry 74, Joseph Catanzarite, 28 November 2026):

    1. Each point and its 95% range come from results/equal_weights_scores.csv, the paper's
       figures under the design of study log entry 73, every play counting the same since 2
       December 2026 (entry 81), every order of the actions for a small model and the usual order for a large
       model, 100,000 play-by-play redraws. Table 4's real mix of plays is no longer used.
    2. The words are the paper's labels: Condition A and B for the small models, Large Models
       Baseline 1 and 2 for the large models, and the heuristic-rules program for the benchmark
       line, whose figure is the CSV's benchmark row.

Both figures show Condition A and Condition B (Large Models Baseline 1 and 2), as before. Each
cost comes from the same calls as before: every order for a small model, the usual order for a
large one. Qwen 2.5 7B ran on Colab, so Figure 5 draws it after a divider, with no cost.

    uv run --with matplotlib --with numpy python figures/make_figures_equal_weights.py
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import make_figures_table4 as t4  # noqa: E402

sc, srm, mf = t4.sc, t4.srm, t4.mf
SCORES_CSV = srm.RESULTS / "equal_weights_scores.csv"
FIG4 = HERE / "fig4_size_equal_weights.png"
FIG5 = HERE / "fig5_cost_equal_weights.png"
CONDITION_OF = {
    "Condition A": "none",
    "Condition B": "components",
    "Large Models Baseline 1": "none",
    "Large Models Baseline 2": "components",
}
BENCHMARK = "Heuristic-rules program"
TEXT = {
    "label": {
        "none": "Game situation only (Condition A, or Large Models Baseline 1)",
        "components": "Plus the success probabilities for a 1st down\n"
        "and a field goal (Condition B, or Baseline 2)",
    },
    "note": (
        "Each point and range is the model+condition's figure on its plays with a valid reply, of "
        "the 300 plays of 2026, every play counting the same, over every order for a small model and the usual order for a "
        "large one."
    ),
    "h_label": "Heuristic-rules program, no language model",
    "large_where": "in Large Models Baseline 1 and 2",
    "with_probs": "Condition B and Large Models Baseline 2",
}


def equal_weight_figures(path=SCORES_CSV):
    """(model, condition) -> ((figure, low, high), orders) for Conditions A and B and both
    baselines, and the heuristic-rules program's (figure, low, high)."""
    model_of = {name: m for m, name in sc.NAMES.items()}
    large = set(t4.models_of("large"))
    figs, h_fig = {}, None
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            point = (float(r["figure_pp"]), float(r["ci95_low_pp"]), float(r["ci95_high_pp"]))
            if r["section"] == "benchmark" and r["model"] == BENCHMARK:
                h_fig = point
            elif r["section"] == "reliability" and r["condition"] in CONDITION_OF:
                m = model_of[r["model"]]
                orders = "usual" if m in large else "every order"
                figs[(m, CONDITION_OF[r["condition"]])] = (point, orders)
    if h_fig is None:
        raise ValueError(f"no {BENCHMARK} row in {path.name}")
    expected = {(m, c) for _, m in t4.size_order() for c in t4.CONDS}
    if set(figs) != expected:
        raise ValueError(f"{path.name} does not hold Conditions A and B for every model")
    return figs, h_fig


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figs, h_fig = equal_weight_figures()
    usage = t4.costs(figs, t4.raw_records())
    for path, fig in (
        (FIG4, t4.fig_size(figs, h_fig, plt, TEXT)),
        (FIG5, t4.fig_cost(figs, usage, h_fig, plt, TEXT)),
    ):
        fig.savefig(path, facecolor=mf.SURFACE)
        plt.close(fig)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
