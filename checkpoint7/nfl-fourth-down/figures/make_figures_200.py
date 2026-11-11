"""Draw the two figures Ian asked for, on the 200 plays, into figures/*.png.

  fig4_size_200.png   win probability given up against model size: the seven small
                      non-reasoning models and the five reasoning models, in order of size,
                      in systems B and C, with 95% ranges that redraw whole games;
  fig5_cost_200.png   win probability given up against cost per 1,000 decisions, for every
                      language model billed through OpenRouter, without numbers (B or E) and
                      with the two success chances (C or F).

The numbers come from scores_200/score_200.py and the sizes from models/model_facts.json. Each
figure also marks the critical value and the gradient-boosted trees of ml_baseline/, which need
no language model. The style and the colors are those of figures/make_figures.py, whose first
two palette slots pass the palette validator on the light surface. Needs matplotlib.

    uv run --with matplotlib --with numpy python figures/make_figures_200.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(STUDY / "scores_200"))

import make_figures as mf  # noqa: E402
import score_200 as sc  # noqa: E402
import score_trial as st  # noqa: E402

FACTS = json.loads((STUDY / "models" / "model_facts.json").read_text())["models"]
COLOR = {"none": mf.SERIES["none"][1], "components": mf.SERIES["components"][1]}
SHORT = {  # two-line names that fit under one tick
    "meta-llama/llama-3.2-1b-instruct": "Llama\n3.2 1B",
    "meta-llama/llama-3.2-3b-instruct": "Llama\n3.2 3B",
    "google/gemma-3-4b-it": "Gemma\n3 4B",
    "qwen/qwen-2.5-7b-instruct": "Qwen\n2.5 7B",
    "cohere/command-r7b-12-2024": "Command\nR7B",
    "meta-llama/llama-3.1-8b-instruct": "Llama\n3.1 8B",
    "mistralai/ministral-8b-2512": "Ministral\n8B",
    "qwen/qwen3.5-9b": "Qwen3.5\n9B",
    "ibm-granite/granite-4.2-8b": "Granite\n4.2 8B",
    "openai/gpt-oss-20b": "gpt-oss\n20b",
    "google/gemma-4-26b-a4b-it": "Gemma 4\n26B A4B",
    "nvidia/nemotron-3-nano-30b-a3b": "Nemotron 3\nNano 30B",
}
LABEL = {
    "none": "No numbers (B, or E for a large model)",
    "components": "Plus the two success chances (C, or F)",
}


def tables():
    """(group -> model -> condition -> the score_200 figures, (model, condition) -> cost and time).

    Each system is priced on its own calls, because the prompts differ in length."""
    key, games = st.load_key(sc.KEY_200), sc.games_of()
    out, usage = {}, {}
    for g in sc.SOURCES:
        recs = sc.load_group(g)
        for cond in ("none", "components"):
            for m, u in sc.usage([r for r in recs if r["condition"] == cond]).items():
                usage[(m, cond)] = u
        by = sc.split(st.score_calls(recs, key))
        out[g] = {
            m: {c: sc.model_scores(rs, games) for c, rs in conds.items()}
            for m, conds in by.items()
        }
    return out, usage


def trees_given():
    games = sc.games_of()
    ml = sc.ml_rows(games)
    return ml[("C", "trees")][0], ml[("B", "trees")][0]


def as_point(s):
    mean, lo, hi = s["given"]
    return {"given": mean, "given_lo": lo, "given_hi": hi}


def size_label(m):
    f = FACTS[m.split("#")[0]]
    text = f"{SHORT[m]}\n{f['parameters'] / 1e9:.1f} B"
    if f.get("active_parameters"):
        text += f"\n{f['active_parameters'] / 1e9:.1f} B active"
    return text


def reference_lines(ax, trees_c):
    ax.axhline(
        st.CRITICAL_VALUE_PP,
        color=mf.INK,
        linewidth=1,
        linestyle=(0, (4, 3)),
        label=f"Critical value, {st.CRITICAL_VALUE_PP:.1f}",
    )
    ax.axhline(
        trees_c,
        color=mf.MUTED,
        linewidth=1,
        linestyle=(0, (1, 2)),
        label=f"Gradient-boosted trees, no language model, {trees_c:.2f}",
    )


def fig_size(tab, plt):
    trees_c, _ = trees_given()
    groups = [("small", list(sc.SMALL)), ("reasoning", list(sc.REASONING))]
    order = []
    for g, models in groups:
        order += [
            (g, m)
            for m in sorted(models, key=lambda m: FACTS[m.split("#")[0]]["parameters"])
        ]
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=150)
    fig.patch.set_facecolor(mf.SURFACE)
    dodge = {"none": -0.15, "components": 0.15}
    for cond in ("none", "components"):
        first = True
        for i, (g, m) in enumerate(order):
            s = tab[g][m].get(cond)
            if s:
                mf._point(
                    ax,
                    i + dodge[cond],
                    as_point(s),
                    COLOR[cond],
                    LABEL[cond].split(" (")[0] if first else None,
                )
                first = False
    split_at = len(groups[0][1]) - 0.5
    ax.axvline(split_at, color=mf.GRID, linewidth=1)
    top = max(
        s["given"][2] for g, m in order for c, s in tab[g][m].items() if c != "full"
    )
    ax.set_ylim(0, top * 1.1)
    for x, text in (
        ((split_at - 0.5) / 2, "Small models, no reasoning"),
        ((split_at + len(order) - 0.5) / 2, "Small reasoning models"),
    ):
        ax.text(x, top * 1.06, text, ha="center", va="top", fontsize=8.5, color=mf.INK)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([size_label(m) for _, m in order], fontsize=7.5)
    ax.set_xlim(-0.6, len(order) - 0.4)
    mf._style(ax, "Win probability given up\n(percentage points, less is better)")
    ax.set_xlabel(
        "Model, in order of size within each group (billions of parameters)",
        color=mf.INK,
        fontsize=9.5,
    )
    ax.grid(axis="x", visible=False)
    reference_lines(ax, trees_c)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right", bbox_to_anchor=(1, 0.93))
    ax.set_title(
        "Figure 4. The 200 plays: small models by size, without and with the two success chances",
        fontsize=10,
        color=mf.INK,
        loc="left",
    )
    fig.tight_layout()
    return fig


def fig_cost(tab, usage, plt):
    trees_c, _ = trees_given()
    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=150)
    fig.patch.set_facecolor(mf.SURFACE)
    labelled = {
        "anthropic/claude-opus-5.5",
        "openai/gpt-5.6-sol",
        "qwen/qwen3.5-9b",
        "mistralai/ministral-8b-2512",
        "google/gemma-4-26b-a4b-it",
    }
    for cond in ("none", "components"):
        first = True
        for g in ("small", "reasoning", "large"):
            for m in sc.LISTED[g]:
                u, s = usage.get((m, cond)), tab[g][m].get(cond)
                if s is None or u is None or u["dollars"] is None or u["colab"]:
                    continue
                mf._point(
                    ax,
                    u["dollars"],
                    as_point(s),
                    COLOR[cond],
                    LABEL[cond] if first else None,
                )
                first = False
                if m in labelled and cond == "none":
                    ax.annotate(
                        sc.NAMES[m].replace(", reasoning on", ""),
                        (u["dollars"], s["given"][0]),
                        xytext=(7, 4),
                        textcoords="offset points",
                        fontsize=7,
                        color=mf.INK,
                    )
    ax.set_xscale("log")
    mf._style(ax, "Win probability given up\n(percentage points, less is better)")
    ax.set_xlabel(
        "Billed cost per 1,000 decisions (US dollars, log scale)",
        color=mf.INK,
        fontsize=9.5,
    )
    reference_lines(ax, trees_c)
    ax.set_ylim(0, None)
    ax.legend(frameon=False, fontsize=7.5, loc="upper right")
    ax.set_title(
        "Figure 5. The 200 plays: win probability given up against cost",
        fontsize=10,
        color=mf.INK,
        loc="left",
    )
    fig.text(
        0.01,
        0.01,
        "Cost counts the language model's bill only. Systems C and F also need nfl4th's two "
        "success chances, computed on a laptop with no bill (results/nfl4th_time.md).\n"
        "Qwen 2.5 7B is left out: its 200-play run was on Colab, with no bill.",
        fontsize=6.8,
        color=mf.MUTED,
        ha="left",
        va="bottom",
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tab, usage = tables()
    for name, fig in (
        ("fig4_size_200.png", fig_size(tab, plt)),
        ("fig5_cost_200.png", fig_cost(tab, usage, plt)),
    ):
        fig.savefig(HERE / name, facecolor=mf.SURFACE)
        plt.close(fig)
        print(f"wrote {HERE / name}")


if __name__ == "__main__":
    main()
