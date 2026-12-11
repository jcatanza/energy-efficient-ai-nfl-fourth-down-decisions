"""Draw the EMC2 paper's Figure 2: each small model's reduction in win-probability loss against Condition A.

    python paper_emc2/figure2.py              (reads results/emc2_figure2_data_449.csv, every play counting the
                                               same; writes paper_emc2/figure2_449.png and .pdf, the paper's picture)
    python paper_emc2/figure2.py --as-drawn   (reads Lu Zhu's checkpoint8/test-results-and-graphs/plays_449/
                                               confidence_interval_analysis.csv, one third per kind of play; writes
                                               paper_emc2/figure2_as_drawn_449.png, her picture of 5 December, with
                                               model ids as labels and no "Filled" legend entry)

Both files hold the 40 comparisons against Condition A, with one Holm adjustment across all 40; figure2_data.py
writes the first with Lu Zhu's method and only the weighting changed. Each point is A's loss minus
the other Condition's loss, so a positive value means the added information helped; the whiskers are the pointwise
95% basic bootstrap intervals of the same file, turned around the same way. A filled marker passes the Holm-adjusted
test at 0.05. The layout follows cell 12 of Lu Zhu's graphs.ipynb, drawn 9 inches wide and saved at the 2,100 x 1,500
pixels of the paper's picture; the paper's version names the models as the paper does and explains both filled and
hollow markers.
"""
import csv
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AS_DRAWN = sys.argv[1:] == ["--as-drawn"]
DATA = (REPO / "checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv" if AS_DRAWN
        else HERE.parent / "results" / "emc2_figure2_data_449.csv")
if sys.argv[1:] not in ([], ["--as-drawn"]):
    sys.exit(__doc__)

# the paper's names, as in figure3_data.py
NAMES = {"google/gemma-3-4b-it": "Gemma 3 4B", "qwen/qwen-2.5-7b-instruct": "Qwen 2.5 7B",
         "meta-llama/llama-3.1-8b-instruct": "Llama 3.1 8B", "mistralai/ministral-8b-2512": "Ministral 8B",
         "qwen/qwen3.5-9b": "Qwen3.5-9B, reasoning on", "qwen/qwen3.5-9b#reasoning-off": "Qwen3.5-9B, reasoning off",
         "ibm-granite/granite-4.2-8b": "Granite 4.2 8B", "openai/gpt-oss-20b": "gpt-oss-20b",
         "google/gemma-4-26b-a4b-it": "Gemma 4 26B A4B", "nvidia/nemotron-3-nano-30b-a3b": "Nemotron 3 Nano 30B A3B"}
STYLES = {"A–B": ("B-A", "#59A14F", "o", -.27), "A–C": ("C-A", "#76B7B2", "D", -.09),
          "A–D": ("D-A", "#9C755F", "s", .09), "A–E": ("E-A", "#B6992D", "^", .27)}

rows = [r for r in csv.DictReader(open(DATA, encoding="utf-8-sig"))
        if r.get("resampling_level", "play") == "play" and r["comparison"] in ("B-A", "C-A", "D-A", "E-A")]
assert len(rows) == 40
assert len({(r["model_id"], r["comparison"]) for r in rows}) == 40
# largest model first, as in cell 12; ties go by model_id, which orders them as cell 12's short labels do
models = sorted({(float(r["model_parameters_billions"]), r["model_id"], r.get("model_label")) for r in rows},
                key=lambda m: (-m[0], m[1]))
assert len(models) == 10 and {m[1] for m in models} == set(NAMES)
place = {m[1]: i for i, m in enumerate(models)}

fig, ax = plt.subplots(figsize=(9, 9 * 1500 / 2100))   # drawn at 9 inches wide, saved at 2,100 x 1,500 pixels
lows, highs = [], []
for label, (comparison, color, marker, offset) in STYLES.items():
    for r in rows:
        if r["comparison"] != comparison:
            continue
        y = place[r["model_id"]] + offset
        gain, low, high = -float(r["mean_difference_pp"]), -float(r["ci95_upper_pp"]), -float(r["ci95_lower_pp"])
        assert low <= high
        lows.append(low); highs.append(high)
        ax.hlines(y, low, high, color=color, linewidth=1.2)
        ax.vlines([low, high], y - .04, y + .04, color=color, linewidth=1.0)
        passed = float(r["p_value_holm"]) < .05
        ax.scatter(gain, y, marker=marker, s=40, edgecolors=color, facecolors=color if passed else "white",
                   linewidths=1.0, zorder=3)
labels = [m[2] if AS_DRAWN else NAMES[m[1]] for m in models]
ax.set_yticks(range(len(models)), labels)
ax.invert_yaxis()
ax.axvline(0, color="black", linestyle="--", linewidth=1)
xlow, xhigh = min(0., *lows), max(0., *highs)
pad = max(.08, (xhigh - xlow) * .06)
ax.set_xlim(math.floor((xlow - pad) * 4) / 4, math.ceil((xhigh + pad) * 4) / 4)
ax.set_xlabel("Reduction in win-probability loss (percentage points)")
ax.grid(axis="x", alpha=.2)
ax.set_axisbelow(True)
handles = [Line2D([0], [0], color=c, marker=m, label=k) for k, (_, c, m, _) in STYLES.items()]
zero = Line2D([0], [0], color="gray", linestyle="--", label="A–A: zero reference")
hollow = Line2D([0], [0], linestyle="none", marker="o", color="gray", markerfacecolor="white", markeredgewidth=1.4,
                label="Hollow: Holm-adjusted p ≥ 0.05")
if AS_DRAWN:
    handles += [zero, hollow]
else:
    blank = Line2D([], [], linestyle="none", label=" ")
    filled = Line2D([0], [0], linestyle="none", marker="o", color="gray", markeredgewidth=1.4,
                    label="Filled: Holm-adjusted p < 0.05")
    handles = handles[:2] + [blank] + handles[2:] + [blank, zero, filled, hollow]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, -.13), ncol=3, frameon=False)
fig.tight_layout()
stem = HERE / ("figure2_as_drawn_449" if AS_DRAWN else "figure2_449")
fig.savefig(str(stem) + ".png", dpi=2100 / 9)
if not AS_DRAWN:
    fig.savefig(str(stem) + ".pdf")
