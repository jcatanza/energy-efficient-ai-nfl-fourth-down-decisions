"""Draw Figures 4 and 5 again from Table 4, into figures/*.png.

  fig4_size_table4.png   win probability given up against model size: all twelve models, the
                         ten small ones in systems B and C, in order of size within two groups,
                         then the two large ones in systems E and F, in a third group, because
                         Anthropic and OpenAI do not publish their sizes;
  fig5_cost_table4.png   win probability given up against cost per 1,000 decisions: every
                         language model billed through OpenRouter, in systems B and C, or E and F
                         for a large model, in order of cost, then Qwen 2.5 7B in a last slot.

The titles carry no figure numbers, because the paper's figures are not yet chosen; the
names Figure 4 and Figure 5 stay only in the study's records.

Each point and its 95% range is the model+system's row of Table 4 (real_mix/score_real_mix.py,
reliability_table): all 300 plays of 2026, re-averaged to the real mix of plays, balanced for
the order of the actions where every order was asked, and otherwise its usual-order figure. The
three retired models are left out, as in Table 4.

Each cost comes from the same calls as its Table 4 figure: every order where the figure is
balanced, else the usual order. Qwen 2.5 7B's runs were on Colab, which bills the card's time,
not each call, so Figure 5 draws it in a last slot of its own, after a divider, with no cost.
Neither figure invents the value it lacks: a size for a large model, or a cost for Qwen 2.5 7B.

Both figures mark the critical value and System H, the program that follows the heuristic rules
with no language model, whose figure is Table 4's last row. The 200-play figures marked the
gradient-boosted trees instead; the trees have no figure on Table 4's 300 plays, so they are
not drawn here. The style, colors and markers are those of figures/make_figures_200.py, which
still draws the 200-play figures of the Phase 3 report.

    uv run --with matplotlib --with numpy python figures/make_figures_table4.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(STUDY / "real_mix"))

import make_figures as mf  # noqa: E402
import make_figures_200 as f200  # noqa: E402
import score_real_mix as srm  # noqa: E402

sc, st = srm.sc, srm.st
FIG4 = HERE / "fig4_size_table4.png"
FIG5 = HERE / "fig5_cost_table4.png"
CONDS = ("none", "components")  # B and C, or E and F for a large model
CONTROL = "qwen/qwen3.5-9b#reasoning-off"
# Qwen3.5-9B with its reasoning off answers without reasoning, so Figure 4 places it with the
# models that do not reason; its tick names it, as Figure 5's does.
SHORT = {
    **f200.SHORT,
    "qwen/qwen3.5-9b": "Qwen3.5 9B\nreasoning on",
    CONTROL: "Qwen3.5 9B\nreasoning off",
}
NAMES = {**f200.COST_NAMES, **SHORT}


def models_of(group):
    return [m for m in sc.LISTED[group] if m not in srm.rt.RETIRED]


def table4(results=srm.RESULTS):
    """(model, condition) -> (Table 4 figure, orders asked), and System H's figure."""
    key, info = srm.load_info()
    counts = srm.real_counts()
    rows_200, between, both_orders = srm.load_orders(key, results)
    _, _, usual_six = srm.usual_table(rows_200, between["usual"], info, counts)
    _, _, balanced_six = srm.balanced_table(both_orders, info, counts)
    h_fig = srm.system_h_figure(info, counts)
    _, rows = srm.reliability_table(balanced_six, usual_six, h_fig)
    letter = {
        (m, s): cond
        for group in ("small", "reasoning", "large")
        for m in models_of(group)
        for cond, s in sc.SYSTEM[group].items()
    }
    figs = {
        (m, letter[(m, s)]): (fig, orders)
        for m, s, orders, fig, _ in rows
        if m != srm.SYSTEM_H
    }
    return figs, h_fig


def raw_records(results=srm.RESULTS):
    """order -> the raw records of the files Table 4 reads, latest record per call."""

    def load(names):
        return [
            r
            for n in names
            if (results / n).exists()
            for r in st.load_latest(results / n)
        ]

    out = {
        "usual": [
            r
            for g in ("small", "reasoning", "large")
            for r in sc.load_group(g, results)
        ]
        + load(srm.BETWEEN_FILES["usual"])
    }
    for order, names in srm.ORDERS_200.items():
        out[order] = load(names) + load(srm.BETWEEN_FILES[order])
    return out


def costs(figs, records):
    """(model, condition) -> score_200.usage of the calls behind its Table 4 figure."""
    out = {}
    for (m, cond), (_, orders) in figs.items():
        use = list(records) if orders == "every order" else ["usual"]
        recs = [
            r
            for o in use
            for r in records[o]
            if r["model_id"] == m and r["condition"] == cond
        ]
        out[(m, cond)] = sc.usage(recs)[m]
    return out


def as_point(fig):
    return {"given": fig[0], "given_lo": fig[1], "given_hi": fig[2]}


def reference_lines(ax, h_fig, h_label="System H, the heuristic rules, no language model"):
    ax.axhline(
        st.CRITICAL_VALUE_PP,
        color=mf.INK,
        linewidth=1,
        linestyle=(0, (4, 3)),
        label=f"Critical value, {st.CRITICAL_VALUE_PP:.1f}",
    )
    ax.axhline(
        h_fig[0],
        color=mf.MUTED,
        linewidth=1,
        linestyle=(0, (1, 2)),
        label=f"{h_label}, {h_fig[0]:.2f}",
    )


def size_order():
    """[(kind, model)]: the models that answer without reasoning, then the reasoning models,
    each group in order of size, then the large models, whose sizes are not published."""

    def by_size(ms):
        return sorted(ms, key=lambda m: f200.FACTS[m.split("#")[0]]["parameters"])

    plain = models_of("small") + [CONTROL]
    reasoning = [m for m in models_of("reasoning") if m != CONTROL]
    return (
        [("small", m) for m in by_size(plain)]
        + [("reasoning", m) for m in by_size(reasoning)]
        + [("large", m) for m in models_of("large")]
    )


def size_label(m):
    if m in models_of("large"):
        return f"{NAMES[m]}\nsize not\npublished"
    f = f200.FACTS[m.split("#")[0]]
    text = f"{SHORT[m]}\n{f['parameters'] / 1e9:.1f} B"
    if f.get("active_parameters"):
        text += f"\n{f['active_parameters'] / 1e9:.1f} B active"
    return text


def footnote(fig, text):
    fig.text(0.01, 0.01, text, fontsize=6.8, color=mf.MUTED, ha="left", va="bottom")


# The images name no table or figure number, because the paper's numbering is not chosen yet.
# The legend says what each prompt holds, as the team's results table does.
LABEL = {
    "none": "Game situation only (B, or E for a large model)",
    "components": "Plus the success probabilities for a 1st down\nand a field goal (C, or F)",
}
TABLE4_NOTE = (
    "Each point and range is the model+system's main result: all 300 plays of 2026, "
    "re-averaged to the real mix of plays, balanced for the order of the actions where every "
    "order was asked."
)
# The words each figure prints. figures/make_figures_equal_weights.py passes its own, in the
# paper's labels, to draw the same two figures from the paper's equal-weight figures.
TABLE4_TEXT = {
    "label": LABEL,
    "note": TABLE4_NOTE,
    "h_label": "System H, the heuristic rules, no language model",
    "large_where": "in systems E and F",
    "with_probs": "systems C and F",
}


def fig_size(figs, h_fig, plt, words=TABLE4_TEXT):
    order = size_order()
    fig, ax = plt.subplots(figsize=(14.5, 6.0), dpi=150)
    fig.patch.set_facecolor(mf.SURFACE)
    dodge = {"none": -0.15, "components": 0.15}
    for cond in CONDS:
        for i, (kind, m) in enumerate(order):
            if (m, cond) in figs:
                f200.point(
                    ax,
                    i + dodge[cond],
                    as_point(figs[(m, cond)][0]),
                    f200.COLOR[cond],
                    f200.MARKER[kind],
                )
    kinds = [kind for kind, _ in order]
    splits = [kinds.count("small") - 0.5, len(kinds) - kinds.count("large") - 0.5]
    for x in sorted(set(splits)):
        if -0.5 < x < len(kinds) - 0.5:  # no divider at an edge, where a group is empty
            ax.axvline(x, color=mf.GRID, linewidth=1)
    top = max(figs[(m, c)][0][2] for _, m in order for c in CONDS if (m, c) in figs)
    ax.set_ylim(0, top * 1.1)
    edges = [-0.5, *splits, len(order) - 0.5]
    for (lo, hi), text in zip(
        zip(edges, edges[1:]),
        (
            "Models that answer without reasoning",
            "Small reasoning models",
            "Large models,\nsize not published",
        ),
    ):
        if hi == lo:  # an empty group gets no heading
            continue
        ax.text(
            (lo + hi) / 2, top * 1.06, text, ha="center", va="top", fontsize=8.5, color=mf.INK
        )
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([size_label(m) for _, m in order], fontsize=7)
    ax.set_xlim(-0.6, len(order) - 0.4)
    mf._style(ax, "Win probability given up\n(percentage points, less is better)")
    ax.set_xlabel(
        "Model, in order of size within each group: billions of parameters, and for a mixture "
        "of experts the billions active, used for each token",
        color=mf.INK,
        fontsize=9.5,
    )
    ax.grid(axis="x", visible=False)
    reference_lines(ax, h_fig, words["h_label"])
    f200.legend(
        ax,
        [(c, words["label"][c]) for c in CONDS],
        ("small", "reasoning", "large"),
        box=True,
        loc="upper right",
        bbox_to_anchor=(1.0, 0.86),  # below the group names, clear of every range
    )
    ax.set_title(
        "Every model by size, without and with the success probabilities for a 1st down and "
        "a field goal",
        fontsize=10,
        color=mf.INK,
        loc="left",
    )
    footnote(
        fig,
        words["note"] + "\nAnthropic and OpenAI do not publish the sizes of "
        + " and ".join(plain_name(m) for m in models_of("large"))
        + f", so the large models stand in a group of their own, {words['large_where']}.",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


def billed(figs, usage):
    """[(kind, model)] for every model billed in both systems, in order of its cost in B or E."""
    out = [
        (g, m)
        for g in ("small", "reasoning", "large")
        for m in models_of(g)
        if all(
            (m, c) in usage
            and not usage[(m, c)]["colab"]
            and usage[(m, c)]["dollars"] is not None
            for c in CONDS
        )
    ]
    return sorted(out, key=lambda gm: usage[(gm[1], "none")]["dollars"])


def unbilled(figs, usage):
    """[(kind, model)] for every model in Table 4 that billed() leaves out: Qwen 2.5 7B, whose
    runs were on Colab. Figure 5 draws them after a divider, with no cost."""
    shown = {m for _, m in billed(figs, usage)}
    out = [
        (g, m)
        for g in ("small", "reasoning", "large")
        for m in models_of(g)
        if m not in shown and all((m, c) in figs for c in CONDS)
    ]
    for _, m in out:
        # Only a Colab run may lack a bill; any other missing cost is a fault in the data.
        if not all(usage[(m, c)]["colab"] for c in CONDS):
            raise ValueError(f"{m} has no cost but did not run on Colab")
    return out


def plain_name(m):
    return NAMES[m].replace("\n", " ")


def fig_cost(figs, usage, h_fig, plt, words=TABLE4_TEXT):
    """One slot per billed model, in order of its cost with the game situation only (B or E),
    then one slot per model with no bill, after a divider.

    The slots show the order of the costs, not their distances; each tick prints the cost
    per 1,000 decisions without and with the success probabilities.
    """
    paid = billed(figs, usage)
    free = unbilled(figs, usage)
    slots = paid + free
    fig, ax = plt.subplots(figsize=(15.5, 6.2), dpi=150)
    fig.patch.set_facecolor(mf.SURFACE)
    dodge = {"none": -0.15, "components": 0.15}
    for i, (kind, m) in enumerate(slots):
        for cond in CONDS:
            f200.point(
                ax,
                i + dodge[cond],
                as_point(figs[(m, cond)][0]),
                f200.COLOR[cond],
                f200.MARKER[kind],
            )
    ax.set_xticks(range(len(slots)))
    ax.set_xticklabels(
        [
            f"{NAMES[m]}\n{f200.dollars(usage[(m, 'none')]['dollars'])}"
            f"\n{f200.dollars(usage[(m, 'components')]['dollars'])}"
            for _, m in paid
        ]
        + [f"{NAMES[m]}\nColab,\nno bill" for _, m in free],
        fontsize=7,
    )
    ax.set_xlim(-0.6, len(slots) - 0.4)
    top = max(figs[(m, c)][0][2] for _, m in slots for c in CONDS)
    ax.set_ylim(0, top * 1.08)
    if free:
        ax.axvline(len(paid) - 0.5, color=mf.GRID, linewidth=1)
    mf._style(ax, "Win probability given up\n(percentage points, less is better)")
    ax.grid(axis="x", visible=False)
    ax.set_xlabel(
        "Model, in order of cost. Under each name, the billed cost per 1,000 decisions in US "
        "dollars: upper, game situation only; lower, with the success probabilities",
        color=mf.INK,
        fontsize=9.5,
    )
    reference_lines(ax, h_fig, words["h_label"])
    f200.legend(
        ax,
        [(c, words["label"][c]) for c in CONDS],
        ("small", "reasoning", "large"),
        box=True,
        loc="upper center",  # over the low ranges in mid-figure, clear of the last slot
    )
    ax.set_title(
        "Win probability given up, with the billed models in order of cost",
        fontsize=10,
        color=mf.INK,
        loc="left",
    )
    spend = [usage[(m, c)]["dollars"] for _, m in paid for c in CONDS]
    footnote(
        fig,
        words["note"] + " Each cost comes from the same calls.\n"
        f"Cost counts the language model's bill only; {words['with_probs']} also need nfl4th's "
        "success probabilities, computed on a laptop with no bill."
        + (
            " "
            + " and ".join(plain_name(m) for _, m in free)
            + ", after the divider, ran on Colab, which bills the card's time, not each call, "
            "so it has no cost per decision."
            if free
            else ""
        )
        + "\n"
        f"The slots show the order of the costs, not their distances: the costs run from "
        f"\\${min(spend):.3f} to \\${max(spend):.2f} per 1,000 decisions.",
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figs, h_fig = table4()
    usage = costs(figs, raw_records())
    for path, fig in (
        (FIG4, fig_size(figs, h_fig, plt)),
        (FIG5, fig_cost(figs, usage, h_fig, plt)),
    ):
        fig.savefig(path, facecolor=mf.SURFACE)
        plt.close(fig)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
