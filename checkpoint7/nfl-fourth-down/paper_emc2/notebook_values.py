"""Record the values Lu Zhu's notebooks plot in the framework document's Figures 1, 2, 3 and 5.

Runs the notebook cells that draw them, unchanged (Lu's words), and writes every bar, point and whisker of the drawn
figure to a Markdown table. The EMC2 paper's Figure 3 takes its response times from the last table (figure3_data.py).
The setting PLAYS (300 or 449) picks the play set, as in the notebooks themselves.

    PLAYS=449 python paper_emc2/notebook_values.py        (writes results/emc2_notebook_values_449.md)
    PLAYS=449 python paper_emc2/notebook_values.py RESULTS_DIR OUT.md

RESULTS_DIR is checkpoint8/test-results-and-graphs. The notebooks' pictures are not saved.
Needs pandas, numpy, matplotlib and ipython.
"""

import json
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.container import BarContainer, ErrorbarContainer  # noqa: E402
import matplotlib.figure  # noqa: E402

# The notebooks save their pictures beside the data; this reader must not change the repo.
matplotlib.figure.Figure.savefig = lambda *_a, **_k: None
plt.savefig = lambda *_a, **_k: None

FIGURES = {
    "Figure 1": ("graphs.ipynb", 6),
    "Figure 2": ("graphs.ipynb", 7),
    "Figure 3": ("graphs.ipynb", 12),
    "Figure 5": ("computational_effeciency_analysis/computational_effeciency_graphs.ipynb", 13),
}

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
LU = REPO / "checkpoint8" / "test-results-and-graphs"


def shown(path):
    """A path as the page prints it: inside the repository when it is there."""
    path = Path(path).resolve()
    return str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)


if len(sys.argv) == 3:
    results, out_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
elif len(sys.argv) == 1:
    # The default page is the 449-play one, so the notebooks must draw the 449 plays.
    if os.environ.setdefault("PLAYS", "449") != "449":
        sys.exit("the default page is the 449-play one: run with PLAYS=449, or give RESULTS_DIR OUT.md")
    results, out_path = LU, HERE.parent / "results" / "emc2_notebook_values_449.md"
else:
    sys.exit(__doc__)
plays = os.environ.get("PLAYS", "300")
rows = [f"# Values plotted in the framework document's Figures 1, 2, 3 and 5, PLAYS={plays}", "",
        f"From the notebooks in {shown(results)}, cells run unchanged.", ""]


def tick_lookup(ax, axis):
    ticks = ax.get_yticks() if axis == "y" else ax.get_xticks()
    labels = [t.get_text() for t in (ax.get_yticklabels() if axis == "y" else ax.get_xticklabels())]
    return list(zip(ticks, labels))


def nearest(lookup, value):
    if not lookup:
        return ""
    pos, label = min(lookup, key=lambda t: abs(t[0] - value))
    label = label.replace("\n", " ")  # a line break would split the table row
    return f"{label} ({value - pos:+.2f})" if abs(value - pos) > 1e-9 else label


def record(name, fig):
    for k, ax in enumerate(fig.axes):
        title = ax.get_title().replace("\n", " ")
        rows.extend([f"## {name}, panel {k + 1}: {title}", "",
                     "| Kind | Series | Category | Value | Low | High |", "|---|---|---|---|---|---|"])
        yticks, xticks = tick_lookup(ax, "y"), tick_lookup(ax, "x")
        for c in ax.containers:
            if isinstance(c, BarContainer):
                horizontal = c.orientation == "horizontal"
                for bar in c.patches:
                    if horizontal:
                        value, pos = bar.get_width() + bar.get_x(), bar.get_y() + bar.get_height() / 2
                        cat = nearest(yticks, pos)
                    else:
                        value, pos = bar.get_height() + bar.get_y(), bar.get_x() + bar.get_width() / 2
                        cat = nearest(xticks, pos)
                    rows.append(f"| bar | {c.get_label()} | {cat} | {value:.4f} | | |")
            elif isinstance(c, ErrorbarContainer):
                _, _, barlines = c.lines
                for coll in barlines:
                    for seg in coll.get_segments():
                        (x0, y0), (x1, y1) = seg[0], seg[-1]
                        if abs(y0 - y1) < 1e-12:
                            rows.append(f"| whisker | {c.get_label()} | {nearest(yticks, y0)} | "
                                        f"| {min(x0, x1):.4f} | {max(x0, x1):.4f} |")
                        else:
                            rows.append(f"| whisker | {c.get_label()} | {nearest(xticks, x0)} | "
                                        f"| {min(y0, y1):.4f} | {max(y0, y1):.4f} |")
        for coll in ax.collections:
            offsets = coll.get_offsets()
            if len(offsets) and type(coll).__name__ == "PathCollection":
                for x, y in offsets:
                    rows.append(f"| point | {coll.get_label()} | {nearest(yticks, y)} | {x:.4f} | | |")
        rows.append("")


for name, (notebook, last) in FIGURES.items():
    path = results / notebook
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    os.chdir(path.parent)
    scope = {"__name__": "__main__", "display": lambda *_a, **_k: None}
    shown = []
    capture = False

    def show(*_a, **_k):
        # As in figures_condition.py: a figure counts when the notebook shows it.
        if capture:
            shown.extend(plt.figure(n) for n in plt.get_fignums())
        else:
            plt.close("all")

    plt.show = show
    plt.rcdefaults()
    for i, cell in enumerate(cells[: last + 1]):
        if cell["cell_type"] != "code":
            continue
        capture = i == last
        exec(compile("".join(cell["source"]), f"{notebook} cell {i}", "exec"), scope)
        if capture:
            show()
    shown = list(dict.fromkeys(shown))
    for k, fig in enumerate(shown):
        record(name if len(shown) == 1 else f"{name} (figure {k + 1} of {len(shown)})", fig)
    if name == "Figure 5":
        # The notebook's own table of the means Figure 5 draws (one bar each).
        table = scope["intervals"].reset_index()
        rows.extend(["## Figure 5, the notebook's table of means", "",
                     "| " + " | ".join(table.columns) + " |", "|" + "---|" * len(table.columns)])
        for rec in table.itertuples(index=False):
            rows.append("| " + " | ".join(f"{v:.2f}" if isinstance(v, float) else str(v).replace("\n", " ")
                                          for v in rec) + " |")
        rows.append("")
    plt.close("all")
    print("read", name, len(shown), "figure(s)", flush=True)

out_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
print("wrote", out_path)
