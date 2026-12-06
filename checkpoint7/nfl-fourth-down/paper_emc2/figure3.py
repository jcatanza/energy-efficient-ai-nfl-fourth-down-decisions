"""Draw the EMC2 paper's Figure 3: win probability lost against cost, energy and response time, all Conditions.

    python paper_emc2/figure3.py        (reads results/emc2_figure3_data_449.csv, writes paper_emc2/figure3_449.png and .pdf)
    python paper_emc2/figure3.py DATA.csv OUT_STEM

Shows the configurations with a mean loss below 1 point. Colors are those of Figure 1 and shapes those of Figure 2, so
that a reader who cannot tell the colors apart still sees the Condition. The gray line joins the configurations that no
other configuration beats on both measures of a panel; these, the large models and Gemma 4 in Condition B, the only
small model that passes H1, are named with their Condition. 7.0 x 3.8 inches.
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patheffects import withStroke

HERE = Path(__file__).resolve().parent
if len(sys.argv) not in (1, 3):
    sys.exit(__doc__)
DATA, STEM = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else (
    HERE.parent / "results" / "emc2_figure3_data_449.csv", str(HERE / "figure3_449"))
rows = list(csv.DictReader(open(DATA)))
for r in rows:
    for k in ("loss", "cost_usd_per_1000", "wh_per_1000_low", "wh_per_1000_high", "seconds"):
        r[k] = float(r[k])
    r["wh"] = (r["wh_per_1000_low"] * r["wh_per_1000_high"]) ** 0.5
rows = [r for r in rows if r["loss"] < 1]
SHORT = {"Gemma 3 4B": "Gemma 3", "Qwen 2.5 7B": "Qwen 2.5", "Llama 3.1 8B": "Llama 3.1", "Ministral 8B": "Ministral",
         "Qwen3.5-9B, reasoning on": "Qwen3.5 on", "Qwen3.5-9B, reasoning off": "Qwen3.5 off", "Granite 4.2 8B": "Granite",
         "gpt-oss-20b": "gpt-oss", "Gemma 4 26B A4B": "Gemma 4", "Nemotron 3 Nano 30B A3B": "Nemotron",
         "GPT-5.6 Sol": "GPT-5.6", "Claude Opus 5.5": "Claude"}
COLOR = {"A": "#4c78a8", "B": "#59a14f", "C": "#76b7b2", "D": "#9c755f", "E": "#b6992d"}      # Figure 1
SHAPE = {"A": "v", "B": "o", "C": "D", "D": "s", "E": "^"}                                    # Figure 2; A has no mark there
SIZE = {"v": 30, "o": 28, "D": 22, "s": 25, "^": 30}
WORDS = {"A": "A: actions + game state", "B": "B: A + success probabilities", "C": "C: A + success probabilities + expected points",
         "D": "D: A + heuristic rules", "E": "E: A + heuristic rules + success probabilities"}
PANELS = [("cost_usd_per_1000", "Cost (USD per 1,000 calls)", (0.005, 30), (0.01, 0.1, 1, 10)),
          ("wh", "Estimated energy (Wh per 1,000 calls)", (1.8, 6000), (10, 100, 1000)),
          ("seconds", "Response time (seconds per reply)", (0.5, 420), (1, 10, 100))]
# where a name stands: (x, y) in the units of the axes; a thin line leads to the mark. Only the named marks appear here.
PLACE = {"cost_usd_per_1000": {("Llama 3.1", "C"): (0.03, 1.0), ("Qwen 2.5", "E"): (0.055, 0.53), ("Ministral", "C"): (0.0185, 0.25),
                               ("gpt-oss", "D"): (0.0175, 0.175), ("Nemotron", "D"): (0.032, 0.07), ("Gemma 4", "C"): (0.5, 0.115),
                               ("Gemma 4", "B"): (1.7, 0.222), ("GPT-5.6", "B"): (3.0, 0.385), ("Claude", "A"): (7.0, 0.07)},
         "wh": {("Qwen 2.5", "E"): (15, 0.53), ("Ministral", "C"): (6.2, 0.215), ("Nemotron", "D"): (13, 0.14), ("Gemma 4", "C"): (52, 0.075),
                ("Gemma 4", "B"): (250, 0.215), ("GPT-5.6", "B"): (680, 0.385), ("Claude", "A"): (1450, 0.07)},
         "seconds": {("Qwen 2.5", "E"): (2.3, 0.545), ("Ministral", "C"): (1.38, 0.25), ("Nemotron", "D"): (1.65, 0.15), ("Gemma 4", "C"): (28, 0.115),
                     ("Gemma 4", "B"): (66, 0.205), ("GPT-5.6", "B"): (4.6, 0.465), ("Claude", "A"): (6.2, 0.06)}}
INK, GRAY = "#0b0b0b", "#8a8984"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 7.5,
                     "pdf.fonttype": 42, "axes.linewidth": 0.6})
fig, axes = plt.subplots(1, 3, figsize=(7.0, 3.8), sharey=True)
for ax, (key, label, limits, ticks) in zip(axes, PANELS):
    best = [r for r in rows if not any(o[key] <= r[key] and o["loss"] <= r["loss"] and o is not r for o in rows)]
    best.sort(key=lambda r: r[key])
    print(key, "not beaten on both:", [(SHORT[r["model"]], r["condition"]) for r in best])
    ax.plot([r[key] for r in best], [r["loss"] for r in best], color=GRAY, lw=1.0, zorder=1)
    ax.set_xscale("log")
    for r in rows:
        large, c = r["kind"] == "large", r["condition"]
        if key == "wh" and large:
            ax.plot([r["wh_per_1000_low"], r["wh_per_1000_high"]], [r["loss"]] * 2, color=INK, lw=0.8, zorder=2, marker="|", ms=4, mew=0.8)
        # the triangle of Condition A stands in front of the circle of Condition B, which is larger
        ax.scatter(r[key], r["loss"], s={"A": 26, "B": 46}[c] if large else SIZE[SHAPE[c]], marker=SHAPE[c], color=COLOR[c],
                   edgecolor=INK if large else "white", linewidth=0.9 if large else 0.5, zorder=(5 if c == "A" else 4) if large else 3)
        spot = PLACE[key].get((SHORT[r["model"]], c))
        if spot:
            ax.annotate(SHORT[r["model"]] + (" (A, B)" if large else f" ({c})"), (r[key], r["loss"]), spot, ha="center", va="center", fontsize=7, color=INK,
                        weight="bold" if large else "normal", zorder=6, path_effects=[withStroke(linewidth=1.5, foreground="white")],
                        arrowprops=dict(arrowstyle="-", color=GRAY, lw=0.5, shrinkA=0, shrinkB=4 if large else 2.5))
    ax.set_xlim(*limits)
    ax.set_xticks(ticks, [f"{t:g}" if t < 1000 else f"{t:,}" for t in ticks])
    ax.minorticks_off()
    ax.set_xlabel(label)
    ax.set_ylim(0, 1.04)
    ax.grid(color="#e6e5e0", lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(length=2, width=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("Win probability lost per play\n(percentage points; lower is better)")
handles = [plt.Line2D([], [], marker=SHAPE[c], ls="", color=COLOR[c], ms=5, label=WORDS[c]) for c in "ABCDE"]
handles += [plt.Line2D([], [], marker="o", ls="", mfc="white", mec=INK, mew=1.1, ms=5.5, label="Black edge: large model (only A and B)"),
            plt.Line2D([], [], color=GRAY, lw=1, label="Lowest loss at each cost, energy or time")]
blank = plt.Line2D([], [], ls="", label=" ")
handles = handles[:5] + [blank] + handles[5:] + [blank]
order = range(9)
fig.legend(handles=[handles[i] for i in order], loc="upper center", ncol=3, frameon=False, fontsize=7, handletextpad=0.4,
           columnspacing=1.2, labelspacing=0.35)
fig.tight_layout(rect=(0, 0, 1, 0.87), w_pad=0.8)
fig.savefig(STEM + ".png", dpi=300)
fig.savefig(STEM + ".pdf")
