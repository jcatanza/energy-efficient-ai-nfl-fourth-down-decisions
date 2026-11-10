"""Draw the study's three figures from the committed replies, into figures/*.png.

  fig1_size.png    win probability given up against model size, the seven small models,
                   one series per condition, with 95% ranges by resampling plays;
  fig2_cost.png    win probability given up against cost per 1,000 decisions, all nine models,
                   game situation only (systems B and E);
  fig3_kind.png    the same figure as fig 1's game-situation-only series, split into close and
                   clear plays, with the two large models added.

The ranges come from ranges/play_ranges.py, the costs from costs/cost_time.py, the sizes from
score_trial.SIZE_B. Colors are the first three slots of a validated categorical palette, in fixed
order. Needs matplotlib.

    python figures/make_figures.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "ranges"))
sys.path.insert(0, str(STUDY / "costs"))

import cost_time as ct  # noqa: E402
import play_ranges as pr  # noqa: E402
import score_trial as st  # noqa: E402

TRIALS = {
    "small": STUDY / "results" / "trial.jsonl",
    "large": STUDY / "results" / "trial_large.jsonl",
}
SERIES = {  # condition -> (label, color); fixed categorical order
    "none": ("Game situation only", "#2a78d6"),
    "components": ("Plus actions' success probabilities", "#eb6834"),
    "full": ("Plus actions' win probabilities", "#1baf7a"),
}
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
NAMES = {
    "meta-llama/llama-3.2-1b-instruct": "Llama 3.2 1B",
    "meta-llama/llama-3.2-3b-instruct": "Llama 3.2 3B",
    "google/gemma-3-4b-it": "Gemma 3 4B",
    "qwen/qwen-2.5-7b-instruct": "Qwen 2.5 7B",
    "cohere/command-r7b-12-2024": "Command R7B",
    "meta-llama/llama-3.1-8b-instruct": "Llama 3.1 8B",
    "mistralai/ministral-8b-2512": "Ministral 8B",
    "anthropic/claude-opus-5.5": "Claude Opus 5.5",
    "openai/gpt-5.6-sol": "GPT-5.6 Sol",
}
ALWAYS_TRY = "try_for_first_down"
LARGE = ("anthropic/claude-opus-5.5", "openai/gpt-5.6-sol")


def load_rows():
    """All scored calls of both trials, and the key."""
    key = st.load_key()
    rows = []
    for path in TRIALS.values():
        rows += st.score_calls(st.load_latest(path), key)
    return rows, key


def ranges(rows, key, kind=None):
    """(model, condition) -> play_range result, optionally on close or clear plays only."""
    plays = sorted(c for c, k in key.items() if kind is None or k["kind"] == kind)
    out = {}
    for m in NAMES:
        for cond in SERIES:
            mine = [
                r
                for r in rows
                if r["model_id"] == m
                and r["condition"] == cond
                and r["case_id"] in plays
            ]
            res = pr.play_range(mine, plays)
            if res is not None:
                out[(m, cond)] = res
    return out


def always_try(key, kind=None):
    vals = [
        k["deficit"][ALWAYS_TRY]
        for k in key.values()
        if kind is None or k["kind"] == kind
    ]
    return sum(vals) / len(vals)


def cost_per_1000():
    """model -> dollars per 1,000 decisions, from costs/cost_time.py."""
    prices = ct.load_prices()
    out = {}
    for path in TRIALS.values():
        recs = st.load_latest(path)
        for m in {r["model_id"] for r in recs}:
            mine = [r for r in recs if r["model_id"] == m]
            out[m] = 1000 * ct.summary(mine, prices[m])["cost_per_call"]
    return out


def _style(ax, ylabel):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel(ylabel, color=INK, fontsize=10)


def _reference_lines(ax, key, kind=None):
    """The critical value and the always-try rule, named in the legend, not on the plot."""
    ax.axhline(
        1.0, color=INK, linewidth=1, linestyle=(0, (4, 3)), label="Critical value, 1.0"
    )
    ax.axhline(
        always_try(key, kind),
        color=MUTED,
        linewidth=1,
        linestyle=(0, (1, 2)),
        label=f"Always try for a first down, {always_try(key, kind):.2f}",
    )


def _point(ax, x, r, color, label=None):
    ax.errorbar(
        x,
        r["given"],
        yerr=[[r["given"] - r["given_lo"]], [r["given_hi"] - r["given"]]],
        fmt="o",
        markersize=6,
        color=color,
        ecolor=color,
        elinewidth=1.5,
        capsize=0,
        markeredgecolor=SURFACE,
        markeredgewidth=1.5,
        label=label,
    )


def fig_size(rows, key, plt):
    rng = ranges(rows, key)
    fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    order = list(st.SIZE_B)  # already in size order
    dodge = {"none": -0.22, "components": 0.0, "full": 0.22}
    for cond, (label, color) in SERIES.items():
        first = True
        for i, m in enumerate(order):
            if (m, cond) in rng:
                _point(
                    ax, i + dodge[cond], rng[(m, cond)], color, label if first else None
                )
                first = False
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([f"{NAMES[m]}\n{st.SIZE_B[m]:g} B" for m in order], fontsize=7.5)
    ax.set_xlim(-0.6, len(order) - 0.4)
    top = max(r["given_hi"] for r in rng.values())
    ax.set_ylim(0, top * 1.08)
    _style(ax, "Win probability given up\n(percentage points, less is better)")
    ax.set_xlabel(
        "Model, in order of size (billions of parameters)", color=INK, fontsize=10
    )
    ax.grid(axis="x", visible=False)
    _reference_lines(ax, key)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right", ncol=2)
    ax.set_title(
        "Seven small non-reasoning models, by size, with 95% ranges",
        fontsize=10,
        color=INK,
        loc="left",
    )
    fig.tight_layout()
    return fig


def fig_cost(rows, key, plt):
    rng = ranges(rows, key)
    cost = cost_per_1000()
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    color = SERIES["none"][1]
    for m, name in NAMES.items():
        if (m, "none") not in rng:
            continue
        r = rng[(m, "none")]
        _point(ax, cost[m], r, color)
        if m in LARGE:
            right = m == "anthropic/claude-opus-5.5"
            ax.annotate(
                name,
                (cost[m], r["given"]),
                xytext=(8 if right else -8, 0),
                textcoords="offset points",
                ha="left" if right else "right",
                va="center",
                fontsize=7.5,
                color=INK,
            )
    small = [m for m in NAMES if m not in LARGE and (m, "none") in rng]
    ax.annotate(
        "Seven small\nnon-reasoning models",
        (max(cost[m] for m in small), 3.0),
        xytext=(14, 0),
        textcoords="offset points",
        va="center",
        fontsize=7.5,
        color=INK,
    )
    ax.set_xscale("log")
    ax.set_xlim(0.004, 40)
    ax.set_ylim(0, max(r["given_hi"] for r in rng.values()) * 1.12)
    _style(ax, "Win probability given up\n(percentage points, less is better)")
    ax.set_xlabel(
        "Cost per 1,000 decisions (US dollars, log scale)", color=INK, fontsize=10
    )
    _reference_lines(ax, key)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    ax.set_title(
        "Game situation only: win probability given up against cost, with 95% ranges",
        fontsize=10,
        color=INK,
        loc="left",
    )
    fig.tight_layout()
    return fig


def fig_kind(rows, key, plt):
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 4.4), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    order = list(NAMES)
    color = SERIES["none"][1]
    by_kind = {kind: ranges(rows, key, kind) for kind in ("close", "clear")}
    top = max(r["given_hi"] for rng in by_kind.values() for r in rng.values())
    for ax, kind in zip(axes, ("close", "clear")):
        rng = by_kind[kind]
        for i, m in enumerate(order):
            if (m, "none") in rng:
                _point(ax, i, rng[(m, "none")], color)
        ax.set_xticks(range(len(order)))
        ax.set_xticklabels(
            [NAMES[m] for m in order], rotation=60, ha="right", fontsize=7.5
        )
        ax.set_xlim(-0.6, len(order) - 0.4)
        ax.set_ylim(0, top * 1.08)
        _style(
            ax,
            "Win probability given up\n(percentage points)" if kind == "close" else "",
        )
        ax.grid(axis="x", visible=False)
        n = sum(k["kind"] == kind for k in key.values())
        ax.set_title(f"{kind.capitalize()} plays ({n})", fontsize=9, color=INK)
        _reference_lines(ax, key, kind)
        ax.legend(frameon=False, fontsize=7, loc="upper right")
    fig.suptitle(
        "Game situation only, on close and on clear plays, with 95% ranges",
        fontsize=10,
        color=INK,
        x=0.01,
        ha="left",
    )
    fig.tight_layout()
    return fig


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows, key = load_rows()
    for name, draw in (
        ("fig1_size.png", fig_size),
        ("fig2_cost.png", fig_cost),
        ("fig3_kind.png", fig_kind),
    ):
        fig = draw(rows, key, plt)
        fig.savefig(HERE / name, facecolor=SURFACE)
        plt.close(fig)
        print(f"wrote {HERE / name}")


if __name__ == "__main__":
    main()
