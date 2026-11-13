"""Write results/at_a_glance.md: the NFL study's model results on one page.

Joseph Catanzarite asked on 13 November 2026 for a compact, readable summary of the model
results for the team, beside the full table of replies in results/all_replies.csv. Every
number here comes from the study's own scorers, called as functions: scores_200/score_200.py
for the language models, colab/score_nimble.py for Nimble and its base model, and
rules_page/score_rules_2026.py and ml_baseline/ for the choosers that use no language model.
The findings are written from the same numbers, so a later result changes their words as well
as their figures.

All figures are on the 200 test plays of 2026, in the usual order of the actions. Llama 3.2 1B
left the study (study log entries 16 and 27), so it is not shown.

    uvx --with numpy python -I exec_summary/build_at_a_glance.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
for p in (
    STUDY,
    STUDY / "scores_200",
    STUDY / "ml_baseline",
    STUDY / "position",
    STUDY / "real_mix",
    STUDY / "colab",
    STUDY / "rules_page",
):
    sys.path.insert(0, str(p))

import rules_evidence as rev  # noqa: E402
import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402
import score_nimble as sn  # noqa: E402
import score_rules_2026 as sr  # noqa: E402
import score_trial as st  # noqa: E402

OUT_MD = STUDY / "results" / "at_a_glance.md"
AS_OF = "study log entry 37, 13 November 2026"
CONDITIONS = ("none", "components", "full")
SMALL_AT_ONCE = "Small, answers at once"
SMALL_REASONS = "Small, reasons first"
LARGE = "Large"
SCORES = "Small, scores the actions"
CONTROL = "Small, reasoning switched off"
KINDS = (("small", SMALL_AT_ONCE), ("reasoning", SMALL_REASONS), ("large", LARGE))
NIMBLE_NAMES = {
    sn.NIMBLE: "Nimble (Bespoke-Nimble-9B)",
    sn.BASE: "Qwen3.5-9B, scoring the actions without Nimble",
}
COACH = "Coach's real choice (plays where it was an offered action)"
HEURISTICS = "Heuristics extracted from nfl4th"


def language_models():
    """One dict per model: name, kind, {condition: score_200.model_scores}, seconds, cost."""
    key = st.load_key(sc.KEY_200)
    games = sc.games_of()
    rows = []
    for group, kind in KINDS:
        recs = sc.load_group(group)
        scored = sc.split(st.score_calls(recs, key))
        use = sc.usage(recs)
        for model in sc.LISTED[group]:
            if model in rt.RETIRED:
                continue
            figs = {
                c: sc.model_scores(scored[model][c], games)
                if scored[model].get(c)
                else None
                for c in CONDITIONS
            }
            u = use[model]
            rows.append(
                {
                    "name": sc.NAMES[model],
                    "kind": CONTROL if model in sc.CONTROL else kind,
                    "figs": figs,
                    "secs": u["secs"],
                    "dollars": None if u["colab"] else u["dollars"],
                    "colab": u["colab"],
                }
            )
    key_all, _ = sn.rm.load_info()
    by_order = sn.scored_by_order(sn.load_records(), key_all)
    _, rebuilt = sn.rebuild()
    for model, name in NIMBLE_NAMES.items():
        r = rebuilt[model]
        rows.append(
            {
                "name": name,
                "kind": SCORES,
                "figs": {
                    c: sc.model_scores(sn.pick(by_order["usual"], model, c, "c"), games)
                    for c in CONDITIONS
                },
                "secs": r["latency_median_s"],
                "dollars": None,
                "colab": True,
                "colab_dollars": 1000 * r["cost_usd"] / r["valid_replies"],
            }
        )
    return rows, key, games


def choosers(key, games):
    """(name, points given up, plays) for the choosers that use no language model."""
    fixed = st.fixed_strategies(key)
    coach, n_coach = fixed[COACH](None)
    always_try, n_all = fixed["Always try for a first down"](None)
    random_pick, _ = fixed["Random pick among the offered actions"](None)
    trees = sc.ml_rows(games)[("B", "trees")][0]
    plays = sr.load_2026(sr.SETS[0][1])
    rules = sr.score(plays, rev.rules_choice)["mean"]
    fixed_rule = sr.score(plays, rev.fixed_choice)["mean"]
    return [
        ("nfl4th's best action (system A)", 0.0, n_all),
        ("Gradient-boosted trees trained on 2025, game situation only", trees, n_all),
        (HEURISTICS, rules, len(plays)),
        ("The coaches' actual choices", coach, n_coach),
        (
            "Simplest heuristics: try for 1st down only on 4th and 1, else attempt a field "
            "goal at the opponent's 40 or closer, else punt",
            fixed_rule,
            len(plays),
        ),
        ("Always try for a first down", always_try, n_all),
        ("A random choice among the offered actions, on average", random_pick, n_all),
    ]


def given(fig):
    return fig["given"][0]


def is_reliable(fig):
    return fig is not None and sc.reliable(fig["given"]) == "yes"


def cell(fig):
    if fig is None:
        return "not run"
    text = sc.f2(given(fig))
    return f"**{text}**" if is_reliable(fig) else text


def cost_cell(row):
    if row["colab"]:
        return "Colab, no bill"
    return f"${row['dollars']:.2f}"


def names(items):
    items = list(items)
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def findings(rows, chooser_rows):
    """The findings, each a list of sentences built from the figures."""
    out = []
    with_d = [r for r in rows if r["figs"]["full"] is not None]
    d_not = [r for r in with_d if not is_reliable(r["figs"]["full"])]
    sentences = [
        "When the prompt holds nfl4th's win probability after each action (system D), "
        f"{len(with_d) - len(d_not)} of the {len(with_d)} small models are reliable."
    ]
    if d_not:
        worst = max(d_not, key=lambda r: given(r["figs"]["full"]))
        kinds = {r["kind"] for r in d_not}
        who = (
            f"All {len(d_not)} that are not reliable answer at once"
            if kinds == {SMALL_AT_ONCE}
            else f"The {len(d_not)} that are not reliable are "
            f"{names(r['name'] for r in d_not)}"
        )
        sentences.append(
            f"{who}, and {worst['name']} gives up the most, "
            f"{sc.f2(given(worst['figs']['full']))} points."
        )
    out.append(sentences)

    b_ok = [r["name"] for r in rows if is_reliable(r["figs"]["none"])]
    out.append(
        [
            f"With only the game situation, {len(b_ok)} of the {len(rows)} language models "
            "are reliable.",
            *([f"They are {names(b_ok)}."] if b_ok else []),
        ]
    )

    rules = dict((n, v) for n, v, _ in chooser_rows)[HEURISTICS]
    better = [r["name"] for r in rows if given(r["figs"]["none"]) < rules]
    out.append(
        [
            "The heuristics extracted from nfl4th are six rules of thumb in plain words.",
            'One says, "On 4th and 2 or 3, try for the first down."',
            "We wrote them from nfl4th's best actions in the 2025 season.",
            "A program that follows them exactly uses no language model and gives up "
            f"{sc.f2(rules)} points.",
            f"With only the game situation, {names(better)} "
            f"{'gives' if len(better) == 1 else 'give'} up fewer."
            if better
            else "No language model gives up fewer with only the game situation.",
        ]
    )

    small = [r for r in rows if r["kind"] == SMALL_AT_ONCE]
    helped = [
        r for r in small if given(r["figs"]["components"]) < given(r["figs"]["none"])
    ]
    b_mean = st.mean([given(r["figs"]["none"]) for r in small])
    c_mean = st.mean([given(r["figs"]["components"]) for r in small])
    share = (
        f"all {len(small)}"
        if len(helped) == len(small)
        else f"{len(helped)} of the {len(small)}"
    )
    out.append(
        [
            "System C adds the chances of making the first down and the field goal.",
            f"Those chances help {share} small models that answer at once.",
            f"Their average falls from {sc.f2(b_mean)} points to {sc.f2(c_mean)}.",
        ]
    )

    by_name = {r["name"]: r for r in rows}
    nim, base = by_name[NIMBLE_NAMES[sn.NIMBLE]], by_name[NIMBLE_NAMES[sn.BASE]]
    out.append(
        [
            "Nimble is an add-on to Qwen3.5-9B that scores the offered actions without "
            "writing a reply.",
            f"With only the game situation it gives up {sc.f2(given(nim['figs']['none']))} "
            f"points, against {sc.f2(given(base['figs']['none']))} for Qwen3.5-9B without the add-on.",
            f"With the success chances it gives up {sc.f2(given(nim['figs']['components']))},"
            f" against {sc.f2(given(base['figs']['components']))}.",
        ]
    )

    at_once = [r for r in rows if r["kind"] == SMALL_AT_ONCE]
    reasons = [r for r in rows if r["kind"] == SMALL_REASONS]
    opus = by_name["Claude Opus 5.5"]
    out.append(
        [
            f"The small models that answer at once take {min(r['secs'] for r in at_once):.1f}"
            f" to {max(r['secs'] for r in at_once):.1f} seconds per call.",
            f"Those that reason first take {min(r['secs'] for r in reasons):.1f} to "
            f"{max(r['secs'] for r in reasons):.1f} seconds.",
            f"Claude Opus 5.5 costs ${opus['dollars']:.2f} per 1,000 calls, and the "
            "heuristics extracted from nfl4th cost nothing to run.",
        ]
    )
    return out


def report(rows, chooser_rows):
    nimble_cost = next(r["colab_dollars"] for r in rows if r["kind"] == SCORES)
    lines = [
        "# NFL fourth-down study: the results at a glance",
        "",
        "Joseph Catanzarite, with Claude Sonnet as research partner, for the team. "
        f"The results are as of {AS_OF}. "
        "`exec_summary/build_at_a_glance.py` writes this page from the study's scorers.",
        "",
        "nfl4th is a public fourth-down model, and its win probabilities are the study's "
        "answer key. "
        "Each figure is the win probability a choice gives up against nfl4th's best action, "
        "in percentage points per play. The plays are the 200 test plays of 2026. Lower is "
        "better, and 0 "
        "means nfl4th's best action every time. A bold figure is reliable: its whole 95% "
        "range lies under 1 point.",
        "",
        "## What the tables show",
        "",
    ]
    for i, sentences in enumerate(findings(rows, chooser_rows), 1):
        lines.append(f"{i}. " + " ".join(sentences))
    lines += [
        "",
        "## Table 1. Language models",
        "",
        "System B gives the game situation only. C adds the chances of making the first down "
        "and the field goal, and D adds nfl4th's win probability after each action. The large "
        "models answered B and C, which the study calls E and F for them.",
        "",
        "| Model | Kind | B: situation only | C: plus success chances "
        "| D: plus win probabilities | Seconds per call | Cost per 1,000 calls |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        f = r["figs"]
        lines.append(
            f"| {r['name']} | {r['kind']} | {cell(f['none'])} | {cell(f['components'])} "
            f"| {cell(f['full'])} | {r['secs']:.1f} | {cost_cell(r)} |"
        )
    lines += [
        "",
        "## Table 2. Choosers that use no language model",
        "",
        "| Chooser | Points given up | Plays |",
        "|---|---|---|",
    ]
    for name, value, n in chooser_rows:
        lines.append(f"| {name} | {sc.f2(value)} | {n} |")
    lines += [
        "",
        "## Notes",
        "",
        "- A valid reply names an offered action in the requested form. A model's figure "
        "averages its valid replies over three runs with different random seeds. "
        "Nimble and its base model score each prompt once, so their figures have one value "
        "per play.",
        "- The reliable check here comes before the Holm adjustment, a correction for "
        "running many tests at once. Which "
        "results that adjustment counts together is still open (study log, open item 11).",
        "- Every prompt here lists trying for a first down first. Ministral 8B in system C "
        "is reliable here. It is not reliable after the Holm adjustment, or with the order of "
        "the actions balanced (study log entries 19 and 26).",
        "- Seconds per call are wall-clock times on different servers, so they compare only "
        "roughly.",
        "- Qwen 2.5 7B's figures come from its run on Colab, because OpenRouter answered too "
        f"few of its calls. Nimble's Colab time cost about ${nimble_cost:.3f} per 1,000 "
        "decisions.",
        "- The coaches' figure covers only the plays where the coach's real choice was one "
        "of the offered actions.",
        "- Llama 3.2 1B left the study, because its choices follow its random seed rather "
        "than the play.",
        "- The full figures, with their 95% ranges, are in `results/scores_200.md`, "
        "`results/nimble_scores.md` and `results/rules_2026_score.md`. Every model reply is "
        "a row of `results/all_replies.csv`.",
    ]
    return "\n".join(lines) + "\n"


def build():
    rows, key, games = language_models()
    return report(rows, choosers(key, games))


def main():
    OUT_MD.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
