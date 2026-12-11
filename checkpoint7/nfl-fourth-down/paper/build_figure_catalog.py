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
    STUDY / "paper_emc2",
    ROOT / "checkpoint8" / "test-results-and-graphs",
)
LU = "checkpoint8/test-results-and-graphs"
# Lu Zhu's model_performance.py writes this file, and since 8d508be (24 November 2026) the repo
# does not keep it.
PERF_CSV = f"`{LU}/model_performance.csv` (written by `model_performance.py`; not kept in the repo)"
POSITION = f"{LU}/position_bias"
EQUAL_WEIGHTS_DATA = (
    "`checkpoint7/nfl-fourth-down/results/equal_weights_scores.csv`: each model+condition's "
    "figure and 95% range, with every play counting the same (study log entry 81), every order for "
    "a small model and the usual order for a large one, and 100,000 play-by-play redraws."
)
TABLE4_DATA = (
    "Table 4: all 300 plays of 2026, re-averaged to the real mix of plays, balanced for the "
    "order of the actions where every order was asked; each 95% range redraws whole games."
)


# Since 21 November 2026 (commit 6781b17) Lu Zhu's figure files carry her own letters
# (checkpoint8/test-results-and-graphs/scenario_labels.py). The catalog names only the study's
# systems (Joseph Catanzarite, 22 November 2026); this maps a file's letter to its system.
FILE_LETTER_TO_SYSTEM = {"A": "B", "B": "C", "C": "G", "D": "B+H", "E": "C+H", "F": "D"}
# No figure has used D or E since 22 November, when Lu Zhu deleted those charts (ef73857).
LU_DATA = (
    f"{PERF_CSV}, one row per call: both play sets, balanced for the order "
    "of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the "
    "figures differ from Table 4's."
)
GRAPHS = f"`{LU}/graphs.ipynb`, by Lu Zhu"


def position_orders(letter, n):
    system = FILE_LETTER_TO_SYSTEM[letter]
    return {
        "path": f"{POSITION}/position_bias_orders_{letter}_{n}.png",
        "title": f"Accuracy and loss by order of the actions, system {system}, {n}-action plays",
        "shows": (
            f"For system {system} and plays with {n} actions, each model's accuracy and decision "
            "loss in each order of the actions, on the plays and seeds valid in every order. "
            "Descriptive: it does not test a preference for the first position."
        ),
        "data": f"`{POSITION}/position_bias_order_comparison.csv`.",
        "drawn_by": f"`{POSITION}/position_bias.ipynb` and `position_bias.py`, by Lu Zhu",
        "used_in": "Written by Lu Zhu's position-bias notebook; her page does not show it.",
        "status": "Current",
    }


# Current figures first, then the superseded ones, each group in reading order.
FIGURES = [
    {
        "path": "checkpoint7/nfl-fourth-down/paper_emc2/figure2_449.png",
        "title": "Reduction in win probability lost against Condition A",
        "shows": (
            "The EMC2 paper's Figure 2, on all 449 plays: for each of the ten small models, Condition A's loss minus "
            "the loss in Conditions B to E, with pointwise 95% ranges. A filled marker passes the Holm-adjusted test "
            "at 0.05, over all 40 comparisons. The models carry the paper's names."
        ),
        "data": (
            "`checkpoint7/nfl-fourth-down/results/emc2_figure2_data_449.csv`, every play counting the same "
            "(study log entry 92)."
        ),
        "drawn_by": "`checkpoint7/nfl-fourth-down/paper_emc2/figure2.py`",
        "used_in": "The EMC2 paper's Figure 2, from 11 December 2026.",
        "status": "Current",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/paper_emc2/figure3_449.png",
        "title": "Win probability lost against cost, estimated energy and response time",
        "shows": (
            "The EMC2 paper's Figure 3, on all 449 plays: the 38 of 54 model/condition configurations that give "
            "up less than 1 point per play, against cost per 1,000 calls, estimated energy per 1,000 calls and "
            "response time. A gray line joins the configurations that no other one beats on both measures of a "
            "panel."
        ),
        "data": (
            "`checkpoint7/nfl-fourth-down/results/emc2_figure3_data_449.csv`, every play counting the same "
            "(study log entries 81 and 82)."
        ),
        "drawn_by": "`checkpoint7/nfl-fourth-down/paper_emc2/figure3.py`",
        "used_in": "The EMC2 paper's Figure 3.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_performance_tests_A_to_E.png",
        "title": "Small models in systems B, C, G, B+H and C+H",
        "shows": (
            "Each small model's mean win probability lost in the five systems, largest model "
            "first. Lu Zhu redrew it on 24 November (8d508be) to add the B+H and C+H bars of "
            "Qwen3.5-9B with its reasoning on, from its run of 22 November. Replaces `model_performance_BCDG.png`, deleted on 21 November."
        ),
        "data": LU_DATA,
        "drawn_by": f"{GRAPHS}, cell 7",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{LU}/invalid-results-rates.png",
        "title": "Invalid replies of the small models",
        "shows": (
            "Each small model's share of invalid replies, its failed calls over all its calls, "
            "in systems B, C, G, B+H, C+H and D together. Qwen3.5-9B with its reasoning on "
            "counts 9,024 calls, without its B+H and C+H run of 22 November. A last bar shows the "
            "4-bit run of Gemma 4 26B A4B on Colab, 1,800 calls scored in study log entry 29. "
            "Lu Zhu "
            "added it on 22 November, when she deleted `model_performance_D.png` and "
            "`model_performance_E.png`, the charts of B+H and C+H alone."
        ),
        "data": f"{PERF_CSV}, one row per call, invalid replies included.",
        "drawn_by": f"{GRAPHS}, cell 8. No code in the repository saves this file.",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_performance_small_baseline.png",
        "title": "Small models in system D",
        "shows": (
            "Each small model's mean win probability lost in system D, whose prompt holds "
            "nfl4th's win probability after each action, largest model first."
        ),
        "data": LU_DATA,
        "drawn_by": f"{GRAPHS}, cell 5",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_improvement_A_reference.png",
        "title": "Each small model's improvement over system B, in C, G, B+H and C+H",
        "shows": (
            "How much less win probability each small model gives up in systems C, G, B+H and "
            "C+H than in system B: one mark per system, with pointwise 95% intervals. Filled "
            "markers have a Holm-adjusted p under 0.05 within Lu Zhu's own count of 76 "
            "results, which is not one of the study's Holm counts, so the marks are not the "
            "study's verdicts. Replaces `model_improvement_BC_BG.png`, deleted on 21 November."
        ),
        "data": (
            f"`{LU}/confidence_interval_analysis.csv`, rows that redraw plays: balanced for "
            "order, valid replies only, with close, between and clear plays weighted one third "
            "each."
        ),
        "drawn_by": f"{GRAPHS}, cell 12",
        "used_in": "Lu Zhu's graphs notebook.",
        "status": "Current",
    },
    {
        "path": f"{LU}/model_performance_large_baselines.png",
        "title": "The two large models in systems E and F",
        "shows": (
            "Claude Opus 5.5's and GPT-5.6 Sol's mean win probability lost in E and F. Replaces "
            "`model_performance_EF.png`, deleted on 21 November."
        ),
        "data": (
            f"{PERF_CSV}: both play sets, the usual order only, because the "
            "large models answered only that order; valid replies only."
        ),
        "drawn_by": f"{GRAPHS}, cell 6",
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
            "in one system, with a 95% interval that redraws whole games. The systems are B, C, "
            "G and D."
        ),
        "data": f"`{POSITION}/position_bias.csv`, from the runs in every order of the actions.",
        "drawn_by": f"`{POSITION}/position_bias.ipynb` and `position_bias.py`, by Lu Zhu",
        "used_in": "Written by Lu Zhu's position-bias notebook; her page does not show it.",
        "status": "Current",
    },
    {
        "path": f"{POSITION}/position_bias_3_options.png",
        "title": "Preference for the first position, 3-action plays",
        "shows": "As the 2-action figure, for plays with three actions.",
        "data": f"`{POSITION}/position_bias.csv`, from the runs in every order of the actions.",
        "drawn_by": f"`{POSITION}/position_bias.ipynb` and `position_bias.py`, by Lu Zhu",
        "used_in": "Written by Lu Zhu's position-bias notebook; her page does not show it.",
        "status": "Current",
    },
    # The files' letters A, B, C and F: systems B, C, G and D.
    *[position_orders(x, n) for x in ("A", "B", "C", "F") for n in (2, 3)],
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig4_size_equal_weights.png",
        "title": "Figure 4: win probability given up against model size",
        "shows": (
            "All twelve models. The ten small models in Conditions A and B come in order of "
            "size within two groups: the models that answer without reasoning, and the reasoning "
            "models. The two large models in Large Models Baseline 1 and 2 follow in a third "
            "group, with no size, because Anthropic and OpenAI do not publish their sizes. Lines "
            "mark the critical value, 1.0, and the heuristic-rules program, 0.24."
        ),
        "data": EQUAL_WEIGHTS_DATA,
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_equal_weights.py`",
        "used_in": "Planned for the paper's H2 and H3 results; study log entry 74.",
        "status": "Current",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig5_cost_equal_weights.png",
        "title": "Figure 5: win probability given up against cost",
        "shows": (
            "All twelve models. Every model billed through OpenRouter comes in order of its cost "
            "per 1,000 decisions, in Conditions A and B, or Large Models Baseline 1 and 2 for the "
            "two large models. The costs run from $0.017 to $8.21. Qwen 2.5 7B follows in a last "
            "slot, after a divider, with no cost: its runs were on Colab, which bills the card's "
            "time, not each call."
        ),
        "data": EQUAL_WEIGHTS_DATA + " Each cost comes from the same calls as its point.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_equal_weights.py`",
        "used_in": "Planned for the paper's H2 and H3 results; study log entry 74.",
        "status": "Current",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/paper_emc2/figure2_as_drawn_449.png",
        "title": "Reduction in win probability lost against Condition A, as Lu Zhu drew it",
        "shows": (
            "The picture the EMC2 paper had as Figure 2 until 11 December 2026, redrawn from Lu Zhu's table to show "
            "that the program reproduces it: each kind of play counting one third, the models' short identifiers "
            "and no legend entry for filled markers."
        ),
        "data": (
            "`checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv`, each kind of play "
            "counting one third (study log entries 89 and 92)."
        ),
        "drawn_by": "`checkpoint7/nfl-fourth-down/paper_emc2/figure2.py --as-drawn`, after cell 12 of Lu Zhu's notebook",
        "used_in": "No current document; the check behind the paper's new Figure 2.",
        "status": "Superseded by the paper's Figure 2, which counts every play the same",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png",
        "title": "Figure 4: win probability given up against model size",
        "shows": (
            "All twelve models. The ten small models in systems B and C come in order of size "
            "within two groups: the models that answer without reasoning, and the reasoning "
            "models. The two large models in systems E and F follow in a third group, with no "
            "size, because Anthropic and OpenAI do not publish their sizes. Lines mark the "
            "critical value, 1.0, and System H, 0.22."
        ),
        "data": TABLE4_DATA,
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`",
        "used_in": "Planned for the paper's H3 results (outline revision 7); study log entries 57 and 66.",
        "status": "Superseded by the equal-weights figure of the same number: drawn from Table 4 "
        "under the real 2026 mix (study log entry 74)",
    },
    {
        "path": "checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png",
        "title": "Figure 5: win probability given up against cost",
        "shows": (
            "All twelve models. Every model billed through OpenRouter comes in order of its cost "
            "per 1,000 decisions, in systems B and C, or E and F for the two large models. The "
            "costs run from $0.017 to $8.21. Qwen 2.5 7B follows in a last slot, after a "
            "divider, with no cost: its runs were on Colab, which bills the card's time, not "
            "each call."
        ),
        "data": TABLE4_DATA + " Each cost comes from the same calls as its point.",
        "drawn_by": "`checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`",
        "used_in": "Planned for the paper's H3 results (outline revision 7); study log entries 57 and 66.",
        "status": "Superseded by the equal-weights figure of the same number: drawn from Table 4 "
        "under the real 2026 mix (study log entry 74)",
    },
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


# Lu Zhu's figures redrawn on all 449 plays (study log entry 80), in plays_449/.
def on_449(name, shows):
    """The entry of a figure in plays_449/, made from the entry of the same 300-play figure."""
    base = next(f for f in FIGURES if f["path"] == f"{LU}/{name}")
    return {
        "path": f"{LU}/plays_449/{name}",
        "title": f"{base['title']}, all 449 plays",
        "shows": shows or f"{base['shows']} This one is drawn on all 449 plays.",
        "data": base["data"].replace(f"{LU}/", f"{LU}/plays_449/").replace("both play sets", "all three play sets")
        + " All 449 plays (study log entry 80).",
        "drawn_by": base["drawn_by"],
        "used_in": "Not yet used in a document.",
        "status": "Current",
    }


FIGURES_449 = [
    on_449(
        "model_improvement_A_reference.png",
        "How much less win probability each small model gives up in systems C, G, B+H and C+H "
        "than in system B, on all 449 plays: one mark per system, with pointwise 95% intervals. "
        "Filled markers have a Holm-adjusted p under 0.05 within Lu Zhu's count of 40 results.",
    ),
    *[on_449(f"position_bias/position_bias_{n}_options.png", None) for n in (2, 3)],
    *[
        on_449(f"position_bias/position_bias_orders_{x}_{n}.png", None)
        for x in ("A", "B", "C", "F")
        for n in (2, 3)
    ],
]
# After the current figures, before the superseded ones.
FIRST_SUPERSEDED = next(i for i, f in enumerate(FIGURES) if f["status"] != "Current")
FIGURES[FIRST_SUPERSEDED:FIRST_SUPERSEDED] = FIGURES_449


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
    "whether it is current or superseded. Current figures come first. The catalog names every "
    "system by the study's letters, A to H, B+H and C+H. Since 21 November 2026, Lu Zhu's "
    "figure files and the labels inside her images use letters of her own, so each entry's "
    "title gives the system the figure shows."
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
