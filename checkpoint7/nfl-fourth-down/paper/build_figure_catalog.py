"""Build the figure reference for the paper: every figure in the repository, with what it shows.

The reference lists each image under checkpoint7/nfl-fourth-down/figures/ and
checkpoint8/test-results-and-graphs/, with what it shows, the data behind it, the script that
draws it, the documents that use it, and whether it is current or superseded. It writes:

  paper/figure_catalog.md   a page that shows every figure on GitHub, through relative links;
  --html PATH               optionally, one self-contained HTML file with every image inside it,
                            for reading away from GitHub.

The captions live in FIGURES below. A test fails when an image in those folders has no entry,
so a new figure must be described here before the build passes.

    python paper/build_figure_catalog.py [--html PATH]
"""

import argparse
import base64
import html
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parent.parent
OUT_MD = HERE / "figure_catalog.md"
FOLDERS = (
    STUDY / "figures",
    ROOT / "checkpoint8" / "test-results-and-graphs",
)
LU = "checkpoint8/test-results-and-graphs"
POSITION = f"{LU}/position_bias"
TABLE4_DATA = (
    "Table 4: all 300 plays of 2026, re-averaged to the real mix of plays, balanced for the "
    "order of the actions where every order was asked; each 95% range redraws whole games."
)


def position_orders(system, n):
    return {
        "path": f"{POSITION}/position_bias_orders_{system}_{n}.png",
        "title": f"Accuracy and loss by order of the actions, system {system}, {n}-action plays",
        "shows": (
            f"For system {system} and plays with {n} actions, each model's accuracy and decision "
            "loss in each order of the actions, on the plays and seeds valid in every order. "
            "Descriptive: it does not test a preference for the first position."
        ),
        "data": f"`{POSITION}/position_bias_order_comparison.csv` (cell 4 of the notebook).",
        "drawn_by": f"`{POSITION}/position_bias.ipynb`, by Lu Zhu",
        "used_in": "Listed among the outputs of Lu Zhu's position-bias page, not shown there.",
        "status": "Current",
    }


# Current figures first, then the superseded ones, each group in reading order.
FIGURES = [
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png",
        "title": "Figure 4: win probability given up against model size",
        "shows": (
            "The ten small models in systems B and C, in order of size within two groups: the "
            "models that answer without reasoning, and the reasoning models. Lines mark the "
            "critical value, 1.0, and System H, 0.22."
        ),
        "data": TABLE4_DATA,
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`",
        "used_in": "Planned for the paper's H3 results (outline revision 7); study log entry 57.",
        "status": "Current",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png",
        "title": "Figure 5: win probability given up against cost",
        "shows": (
            "Every model billed through OpenRouter, in order of its cost per 1,000 decisions, in "
            "systems B and C, or E and F for the two large models. The costs run from $0.017 to "
            "$8.21. Qwen 2.5 7B is left out, because its runs on Colab had no bill."
        ),
        "data": TABLE4_DATA + " Each cost comes from the same calls as its point.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`",
        "used_in": "Planned for the paper's H3 results (outline revision 7); study log entry 57.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_performance_BCDG.png",
        "title": "Small models in systems B, C, D and G",
        "shows": "Each small model's mean win probability lost in systems B, C, D and G.",
        "data": (
            f"`{LU}/model_performance.csv`, one row per call: both play sets, balanced for the "
            "order of the actions, valid replies only. Plays count equally, not by the real 2026 "
            "mix, so the figures differ from Table 4's."
        ),
        "drawn_by": f"`{LU}/graphs.ipynb`, by Lu Zhu",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_improvement_BC_BG.png",
        "title": "Each small model's improvement over system B, in C and in G",
        "shows": (
            "How much less win probability each small model gives up in system C and in system G "
            "than in system B, with 95% intervals and Holm-adjusted significance marks."
        ),
        "data": (
            f"`{LU}/confidence_interval_analysis.csv`: balanced for order, valid replies only, "
            "with close, between and clear plays weighted one third each."
        ),
        "drawn_by": f"`{LU}/graphs.ipynb`, by Lu Zhu",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_performance_EF.png",
        "title": "The two large models in systems E and F",
        "shows": "Claude Opus 5.5's and GPT-5.6 Sol's mean win probability lost in E and F.",
        "data": (
            f"`{LU}/model_performance.csv`: both play sets, the usual order only, because the "
            "large models answered only that order."
        ),
        "drawn_by": f"`{LU}/graphs.ipynb`, by Lu Zhu",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{POSITION}/position_bias_2_options.png",
        "title": "Preference for the first position, 2-action plays",
        "shows": (
            "Lift: how much more often a model picks the same action on the same play when that "
            "action is listed first rather than later, in percentage points. Three panels: all "
            "offered actions, nfl4th's best action, and the other actions. Each dot is one model "
            "in one system, with a 95% interval that redraws whole games."
        ),
        "data": f"`{POSITION}/position_bias.csv`, from the runs in every order of the actions.",
        "drawn_by": f"`{POSITION}/position_bias.ipynb`, by Lu Zhu",
        "used_in": "Lu Zhu's position-bias page, `position_bias.md`, as a primary graph.",
        "status": "Current",
    },
    {
        "path": f"{POSITION}/position_bias_3_options.png",
        "title": "Preference for the first position, 3-action plays",
        "shows": "As the 2-action figure, for plays with three actions.",
        "data": f"`{POSITION}/position_bias.csv`, from the runs in every order of the actions.",
        "drawn_by": f"`{POSITION}/position_bias.ipynb`, by Lu Zhu",
        "used_in": "Lu Zhu's position-bias page, `position_bias.md`, as a primary graph.",
        "status": "Current",
    },
    *[position_orders(s, n) for s in ("B", "C", "D", "G") for n in (2, 3)],
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig4_size_200.png",
        "title": "Figure 4 of the Phase 3 report: size, on the 200 plays",
        "shows": (
            "Small models by size in systems B and C, including the three models that later "
            "left the study, with the gradient-boosted trees as a reference line."
        ),
        "data": "The 200 test plays alone, in the usual order, weighted equally.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_200.py`",
        "used_in": "`checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.",
        "status": "Superseded by Figure 4 from Table 4",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png",
        "title": "Figure 5 of the Phase 3 report: cost, on the 200 plays",
        "shows": "Models in order of cost, in systems B and C, or E and F.",
        "data": "The 200 test plays alone, in the usual order, weighted equally.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_200.py`",
        "used_in": "`checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.",
        "status": "Superseded by Figure 5 from Table 4",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig1_size.png",
        "title": "Figure 1 of the Phase 2 report: size, on the 50 plays",
        "shows": "The seven small models of the time by size, one series per condition.",
        "data": "The first 50 study plays; each 95% range redraws plays.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures.py`",
        "used_in": (
            "`checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and "
            "`nfl_trial_report_for_ian_2026-11-10.md`."
        ),
        "status": "Superseded by Figure 4 from Table 4",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig2_cost.png",
        "title": "Figure 2 of the Phase 2 report: cost, on the 50 plays",
        "shows": "All nine models of the time by cost, with the game situation only (B and E).",
        "data": "The first 50 study plays.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures.py`",
        "used_in": (
            "`checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and "
            "`nfl_trial_report_for_ian_2026-11-10.md`."
        ),
        "status": "Superseded by Figure 5 from Table 4",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig3_kind.png",
        "title": "Figure 3 of the Phase 2 report: close and clear plays",
        "shows": (
            "Figure 1's game-situation series split into close and clear plays, with the two "
            "large models added."
        ),
        "data": "The first 50 study plays.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures.py`",
        "used_in": (
            "`checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and "
            "`nfl_trial_report_for_ian_2026-11-10.md`."
        ),
        "status": "Superseded: Table 4 weights close, between and clear plays by the real mix",
    },
]


def images():
    """Every image file in the figure folders, as a path from the repository root."""
    return sorted(
        p.relative_to(ROOT).as_posix()
        for folder in FOLDERS
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.svg")
        for p in folder.rglob(ext)
    )


def check():
    listed = [f["path"] for f in FIGURES]
    if len(listed) != len(set(listed)):
        raise ValueError("a figure is listed twice")
    missing = sorted(set(images()) - set(listed))
    gone = sorted(set(listed) - set(images()))
    if missing or gone:
        raise ValueError(f"not described: {missing}; described but absent: {gone}")


FIELDS = (
    ("shows", "What it shows"),
    ("data", "Data"),
    ("drawn_by", "Drawn by"),
    ("used_in", "Used in"),
    ("status", "Status"),
)
INTRO = (
    "Every figure in the repository, as a reference for the paper. Each entry says what the "
    "figure shows, the data behind it, the script that draws it, the documents that use it, and "
    "whether it is current or superseded. Current figures come first."
)


def markdown():
    check()
    n_current = sum(f["status"] == "Current" for f in FIGURES)
    lines = [
        "# Figures for the paper: a reference",
        "",
        "Written by `paper/build_figure_catalog.py`; edit the captions there, not here.",
        "",
        INTRO,
        f"There are {len(FIGURES)} figures: {n_current} current and "
        f"{len(FIGURES) - n_current} superseded.",
        "",
        "| # | Figure | Status |",
        "|---|---|---|",
    ]
    lines += [
        f"| {i} | {f['title']} | {f['status']} |" for i, f in enumerate(FIGURES, 1)
    ]
    for i, f in enumerate(FIGURES, 1):
        rel = Path("../../..") / f["path"]  # from checkpoint7/nfl-fourth-down/paper/
        lines += [
            "",
            f"## {i}. {f['title']}",
            "",
            f"![{f['title']}]({rel.as_posix()})",
            "",
        ]
        lines += [f"- **{label}:** {f[key]}" for key, label in FIELDS]
        lines += [f"- **File:** `{f['path']}`"]
    return "\n".join(lines) + "\n"


def inline(text):
    """Markdown backticks to <code>, with every other character escaped."""
    parts = html.escape(text).split("`")
    return "".join(f"<code>{p}</code>" if i % 2 else p for i, p in enumerate(parts))


MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg": "image/svg+xml",
}


def html_page():
    check()
    style = (
        "body{font-family:Arial,Helvetica,sans-serif;max-width:1100px;margin:24px auto;"
        "padding:0 16px;color:#0b0b0b;background:#fcfcfb;line-height:1.45}"
        "img{max-width:100%;border:1px solid #e4e3df}code{font-size:90%}"
        "table{border-collapse:collapse}td,th{border:1px solid #888;padding:4px 8px;"
        "text-align:left}h2{margin-top:40px}"
    )
    rows = "".join(
        f"<tr><td>{i}</td><td>{inline(f['title'])}</td><td>{inline(f['status'])}</td></tr>"
        for i, f in enumerate(FIGURES, 1)
    )
    n_current = sum(f["status"] == "Current" for f in FIGURES)
    body = [
        "<h1>Figures for the paper: a reference</h1>",
        f"<p>{inline(INTRO)} There are {len(FIGURES)} figures: {n_current} current and "
        f"{len(FIGURES) - n_current} superseded.</p>",
        f"<table><tr><th>#</th><th>Figure</th><th>Status</th></tr>{rows}</table>",
    ]
    for i, f in enumerate(FIGURES, 1):
        data = base64.b64encode((ROOT / f["path"]).read_bytes()).decode("ascii")
        items = "".join(
            f"<li><b>{label}:</b> {inline(f[key])}</li>" for key, label in FIELDS
        )
        body += [
            f"<h2>{i}. {inline(f['title'])}</h2>",
            f'<img alt="{html.escape(f["title"])}" src="data:{MIME[Path(f["path"]).suffix.lower()]};base64,{data}">',
            f"<ul>{items}<li><b>File:</b> <code>{html.escape(f['path'])}</code></li></ul>",
        ]
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Figures for the paper</title><style>{style}</style></head><body>"
        + "\n".join(body)
        + "</body></html>\n"
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--html", type=Path, help="also write the self-contained HTML here")
    args = ap.parse_args(argv)
    OUT_MD.write_text(markdown(), encoding="utf-8")
    print(f"wrote {OUT_MD}")
    if args.html:
        args.html.write_text(html_page(), encoding="utf-8")
        print(f"wrote {args.html}")


if __name__ == "__main__":
    sys.exit(main())
