"""Write results/at_a_glance.md: the NFL study's model results on one page.

Joseph Catanzarite asked on 13 November 2026 for a compact, readable summary of the model
results for the team, beside the full table of replies in results/all_replies.csv. Every
number here comes from the study's own scorers, called as functions: scores_200/score_200.py
for the language models, colab/score_nimble.py for Nimble and its base model,
colab/score_tev1.py for the Tev1 models and their base models, and
rules_page/score_rules_2026.py and ml_baseline/ for the choosers that use no language model.
The findings are written from the same numbers, so a later result changes their words as well
as their figures.

All figures are on the 200 test plays of 2026, in the usual order of the actions. Llama 3.2 1B
left the study (study log entries 16 and 27), so it is not shown.

    uvx --with numpy python -I exec_summary/build_at_a_glance.py
"""

import json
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
import score_gemma4_colab as g4  # noqa: E402
import score_nimble as sn  # noqa: E402
import score_real_mix as rm  # noqa: E402
import score_rules_2026 as sr  # noqa: E402
import score_tev1 as t1  # noqa: E402
import score_trial as st  # noqa: E402
import table_csvs  # noqa: E402

OUT_MD = STUDY / "results" / "at_a_glance.md"
AS_OF = "study log entry 44, 16 November 2026"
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
TEV1_NAMES = {
    t1.TEV1_4B: "Tev1 4B",
    t1.QWEN_4B: "Qwen3.5-4B (Tev1 4B's base model)",
    t1.TEV1_08B: "Tev1 0.8B",
    t1.QWEN_08B: "Qwen3.5-0.8B (Tev1 0.8B's base model)",
}
COACH = "Coach's real choice (plays where it was an offered action)"
HEURISTICS = "System H"
SIMPLEST = (
    "Simplest heuristics: try for 1st down only on 4th and 1, else attempt a field "
    "goal at the opponent's 40 or closer, else punt"
)
COACHES = "The coaches' actual choices"
ALWAYS_TRY = "Always try for a first down"
RANDOM_PICK = "A random choice among the offered actions, on average"
GEMMA_COLAB = "Gemma 4 26B A4B, 4-bit weights on Colab"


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
                    "energy": None,
                }
            )
    info, summary, recs = g4.rebuild()  # raises if a figure differs from run_info
    gemma = g4.scored(recs, key)
    at = next(i for i, r in enumerate(rows) if r["name"] == sc.NAMES[g4.MODEL])
    rows.insert(
        at + 1,
        {
            "name": GEMMA_COLAB,
            "kind": SMALL_REASONS,
            "figs": {c: sc.model_scores(gemma[c], games) for c in CONDITIONS},
            "secs": summary["latency_median_s"],
            "dollars": None,
            "colab": True,
            "energy": per_thousand(summary),
            "variant": True,  # the same model as the row above, so findings count it once
        },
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
                "energy": per_thousand(r),
            }
        )
    by_order_tev1 = sn.scored_by_order(t1.load_records(), key_all)
    _, rebuilt_tev1 = t1.rebuild()  # raises if a figure differs from run_info
    for model, name in TEV1_NAMES.items():
        r = rebuilt_tev1[model]
        rows.append(
            {
                "name": name,
                "kind": SCORES,
                "figs": {
                    c: sc.model_scores(
                        sn.pick(by_order_tev1["usual"], model, c, "c"), games
                    )
                    for c in CONDITIONS
                },
                "secs": r["latency_median_s"],
                "dollars": None,
                "colab": True,
                "colab_dollars": 1000 * r["cost_usd"] / r["valid_replies"],
                "energy": per_thousand(r),
            }
        )
    return rows, key, games, by_order


def per_thousand(summary):
    """(card energy, energy above idle) per 1,000 valid decisions, in Wh."""
    valid = summary["valid_replies"]
    return (
        1000 * summary["energy_wh"] / valid,
        1000 * summary["energy_above_idle_wh"] / valid,
    )


def between_models(by_order):
    """(name, {condition: model_scores}) for the language models that answered the
    100 between plays, in the usual order of the actions."""
    key_all, (_, _, games_all) = rm.load_info()
    split = sc.split(rm.load_between("usual", key_all))
    out = []
    for group in ("small", "reasoning", "large"):
        for model in sc.LISTED[group]:
            if model in split and model not in rt.RETIRED:
                figs = {
                    c: sc.model_scores(split[model][c], games_all)
                    if split[model].get(c)
                    else None
                    for c in CONDITIONS
                }
                out.append((sc.NAMES[model], figs))
    for model, name in NIMBLE_NAMES.items():
        figs = {
            c: sc.model_scores(sn.pick(by_order["usual"], model, c, "b"), games_all)
            for c in CONDITIONS
        }
        out.append((name, figs))
    by_order_tev1 = sn.scored_by_order(t1.load_records(), key_all)
    for model, name in TEV1_NAMES.items():
        figs = {
            c: sc.model_scores(
                sn.pick(by_order_tev1["usual"], model, c, "b"), games_all
            )
            for c in CONDITIONS
        }
        out.append((name, figs))
    return out


def between_choosers():
    """(name, points given up, plays) on the 100 between plays."""
    fixed = st.fixed_strategies(st.load_key(rm.KEY_BETWEEN))
    coach, n_coach = fixed[COACH](None)
    always_try, n_all = fixed["Always try for a first down"](None)
    random_pick, _ = fixed["Random pick among the offered actions"](None)
    plays = sr.load_2026(sr.SETS[1][1])
    return [
        (HEURISTICS, sr.score(plays, rev.rules_choice)["mean"], len(plays)),
        (COACHES, coach, n_coach),
        (SIMPLEST, sr.score(plays, rev.fixed_choice)["mean"], len(plays)),
        (ALWAYS_TRY, always_try, n_all),
        (RANDOM_PICK, random_pick, n_all),
    ]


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
        (COACHES, coach, n_coach),
        (SIMPLEST, fixed_rule, len(plays)),
        (ALWAYS_TRY, always_try, n_all),
        (RANDOM_PICK, random_pick, n_all),
    ]


def given(fig):
    return fig["given"][0]


def is_reliable(fig):
    """True when the figure passes the reliability test before the Holm adjustment: its whole
    range lies under the critical value. This page reports no verdict after Holm; for that, see
    results/real_mix_scores.md, Table 4 (study log entry 43)."""
    return fig is not None and sc.range_under_bar(fig["given"]) == "yes"


def cell(fig):
    if fig is None:
        return "not run"
    text = sc.f2(given(fig))
    return f"**{text}**" if is_reliable(fig) else text


def c_order(fig):
    """Sort key for Tables 1 and 3: percentage points lost in system C, fewest first."""
    return float("inf") if fig is None else given(fig)


def cost_cell(row):
    if row["colab"]:
        return "Colab, no bill"
    return f"${row['dollars']:.2f}"


def energy_text(row, short):
    return f"{row['energy'][0]:.1f} Wh for {short.get(row['name'], row['name'])}"


def energy_cells(row):
    """The two energy cells: all the card's energy, and the part above its idle draw."""
    if row["energy"] is None:
        return "not measured | not measured"
    total, above = row["energy"]
    return f"{total:.1f} | {above:.1f}"


def names(items):
    items = list(items)
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def findings(all_rows, chooser_rows, between, between_rows):
    """The findings, each a list of sentences built from the figures."""
    rows = [r for r in all_rows if not r.get("variant")]
    out = []
    with_d = [r for r in rows if r["figs"]["full"] is not None]
    d_not = [r for r in with_d if not is_reliable(r["figs"]["full"])]
    sentences = [
        "When the prompt holds nfl4th's win probability after each action (system D), "
        f"{len(with_d) - len(d_not)} of the {len(with_d)} small models pass the reliability "
        "test before the Holm adjustment."
    ]
    if d_not:
        worst = max(d_not, key=lambda r: given(r["figs"]["full"]))
        kinds = {r["kind"] for r in d_not}
        who = (
            f"All {len(d_not)} that do not pass answer at once"
            if kinds == {SMALL_AT_ONCE}
            else f"The {len(d_not)} that do not pass are "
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
            "pass it.",
            *([f"They are {names(b_ok)}."] if b_ok else []),
        ]
    )

    rules = dict((n, v) for n, v, _ in chooser_rows)[HEURISTICS]
    better = [r["name"] for r in rows if given(r["figs"]["none"]) < rules]
    out.append(
        [
            "System H is a program that follows six heuristics extracted from nfl4th. "
            "It is a benchmark, not a test of the hypotheses.",
            'One heuristic says, "On 4th and 2 or 3, try for the first down."',
            "The study wrote the heuristics from nfl4th's best actions in the 2025 season.",
            "System H follows them exactly, uses no language model and gives up "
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
            "Nimble (Bespoke-Nimble-9B), from Bespoke Labs, is a fine-tuned version of "
            "Qwen3.5-9B, adapted to make decisions using LoRA (low-rank adaptation).",
            "LoRA trains about 165 MiB of added weights, while Qwen3.5-9B's own weights "
            "stay unchanged.",
            "Nimble writes no reply: in one pass it gives each offered action a "
            "probability and picks the most probable.",
            "Switching the added weights off gives back plain Qwen3.5-9B, so the "
            "comparison isolates the fine-tuning.",
            f"With only the game situation Nimble gives up "
            f"{sc.f2(given(nim['figs']['none']))} points, against "
            f"{sc.f2(given(base['figs']['none']))} for Qwen3.5-9B without the added weights.",
            f"With the success chances it gives up {sc.f2(given(nim['figs']['components']))},"
            f" against {sc.f2(given(base['figs']['components']))}.",
        ]
    )

    t4, b4 = by_name[TEV1_NAMES[t1.TEV1_4B]], by_name[TEV1_NAMES[t1.QWEN_4B]]
    t08, b08 = by_name[TEV1_NAMES[t1.TEV1_08B]], by_name[TEV1_NAMES[t1.QWEN_08B]]
    choices = t1.choice_counts(t1.load_records()[("200", "usual")])
    always = [
        TEV1_NAMES[m]
        for m in (t1.TEV1_4B, t1.TEV1_08B)
        if choices[(m, "none")]["try_for_first_down"]
        == sum(choices[(m, "none")].values())
    ]
    always_try = dict((n, v) for n, v, _ in chooser_rows)[ALWAYS_TRY]
    out.append(
        [
            "Tev1 4B and Tev1 0.8B, from Together AI, are Qwen3.5-4B and Qwen3.5-0.8B "
            "retrained in full to make decisions.",
            "They are scored the way Nimble is, beside the models they were retrained from.",
            *(
                [
                    f"With only the game situation, {names(always)} "
                    f"{'tries' if len(always) == 1 else 'try'} for a first down on every play, "
                    f"so {'it gives' if len(always) == 1 else 'each gives'} up "
                    f"{sc.f2(always_try)} points, as the rule of always trying does."
                ]
                if always
                else []
            ),
            f"With the success chances, Tev1 4B gives up {sc.f2(given(t4['figs']['components']))}"
            f" points, against {sc.f2(given(b4['figs']['components']))} for Qwen3.5-4B.",
            f"With the win probabilities, Tev1 0.8B gives up "
            f"{sc.f2(given(t08['figs']['full']))}, against "
            f"{sc.f2(given(b08['figs']['full']))} for Qwen3.5-0.8B.",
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
            f"Claude Opus 5.5 costs ${opus['dollars']:.2f} per 1,000 calls, and "
            "System H costs nothing to run.",
        ]
    )

    short = {
        GEMMA_COLAB: "Gemma 4 26B A4B with 4-bit weights",
        NIMBLE_NAMES[sn.NIMBLE]: "Nimble",
        NIMBLE_NAMES[sn.BASE]: "Nimble's base model",
        TEV1_NAMES[t1.QWEN_4B]: "Qwen3.5-4B",
        TEV1_NAMES[t1.QWEN_08B]: "Qwen3.5-0.8B",
    }
    measured = [r for r in all_rows if r["energy"] is not None]
    out.append(
        [
            "Only the Colab runs measured the card's energy, with a monitor that read its "
            "power once a second.",
            f"Per 1,000 decisions, the card used {energy_text(measured[0], short)}.",
            *(
                [f"It used {names(energy_text(r, short) for r in measured[1:])}."]
                if measured[1:]
                else []
            ),
            "Different cards ran these runs, so the figures compare only roughly.",
        ]
    )

    b_ok = [name for name, figs in between if is_reliable(figs["none"])]
    least = min(
        ((name, given(figs["none"])) for name, figs in between if figs["none"]),
        key=lambda pair: pair[1],
    )
    heuristics = dict((n, v) for n, v, _ in between_rows)[HEURISTICS]
    out.append(
        [
            f"Of the {len(between)} language models that answered the 100 between plays, "
            f"{len(b_ok)} {'passes' if len(b_ok) == 1 else 'pass'} the reliability test before "
            "the Holm adjustment with only the game situation.",
            f"{least[0]} gives up the least there, {sc.f2(least[1])} points, against "
            f"{sc.f2(heuristics)} for System H.",
        ]
    )
    return out


ACTION_WORDS = {
    "try_for_first_down": "trying for a first down",
    "field_goal": "a field goal",
    "punt": "a punt",
}


def kind_of(gap):
    """close, between or clear, by the thresholds cases/build_cases.py uses."""
    if gap < sr.bc.CLOSE_BELOW:
        return "close"
    return "clear" if gap >= sr.bc.CLEAR_FROM else "between"


def plays_section():
    """The lines that define close, between and clear plays, from the answer keys."""
    cases = json.loads(sc.KEY_200.read_text(encoding="utf-8"))["cases"]
    first = cases[0]
    (top, p_top), (second, p_second) = sorted(
        first["win_probability"].items(), key=lambda kv: -kv[1]
    )[:2]
    gap = 100 * (p_top - p_second)
    if kind_of(gap) != first["kind"]:
        raise ValueError(
            f"{first['case_id']}: its gap gives {kind_of(gap)}, the key {first['kind']}"
        )
    test = {
        k: sum(c["kind"] == k for c in cases) for k in ("close", "between", "clear")
    }
    real = rm.by_kind(rm.real_counts(), rm.ALL_SIX)
    close, clear = sr.bc.CLOSE_BELOW, sr.bc.CLEAR_FROM
    low, high = sr.bc.LIVE_LOW, sr.bc.LIVE_HIGH
    return [
        "## Close, between and clear plays",
        "",
        "nfl4th gives each action a play offers a chance to win. A play's gap is the "
        "difference between the chances of its two best actions, in percentage points. "
        f"For example, on play {first['case_id']} nfl4th gives {ACTION_WORDS[second]} a "
        f"{100 * p_second:.1f}% chance to win and {ACTION_WORDS[top]} {100 * p_top:.1f}%. "
        f"The gap is {gap:.2f} points, so the play is {first['kind']}.",
        "",
        f"- A close play has a gap under {close:g} points.",
        f"- A between play has a gap of {close:g} points or more, but under {clear:g}.",
        f"- A clear play has a gap of {clear:g} points or more.",
        "",
        "The study leaves out fourth downs that come when the game is nearly decided. "
        f"On such a play, nfl4th gives its best action under a {low:g}% or over a {high:g}% "
        f"chance to win. In 2026, {sum(real.values()):,} fourth downs remain: "
        f"{real['close']:,} close, {real['between']:,} between and {real['clear']:,} clear. "
        f"The 200 test plays hold {test['close']} close plays and {test['clear']} clear "
        "ones. The 100 between plays add the kind they lack. Tables 1 and 2 use the 200 test "
        "plays, and Tables 3 and 4 use the 100 between plays.",
        "",
    ]


def report(rows, chooser_rows, between, between_rows):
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
        "in percentage points per play. Lower is better, and 0 means nfl4th's best action "
        "every time. A bold figure passes the reliability test before the Holm adjustment: "
        "its whole 95% range lies under 1 point.",
        "",
        *plays_section(),
        "## What the tables show",
        "",
    ]
    for i, sentences in enumerate(
        findings(rows, chooser_rows, between, between_rows), 1
    ):
        lines.append(f"{i}. " + " ".join(sentences))
    lines += [
        "",
        "## Table 1. Language models",
        "",
        "System B gives the game situation only. C adds the chances of making the first down "
        "and the field goal, and D adds nfl4th's win probability after each action. The large "
        "models answered B and C, which the study calls E and F for them. The rows run from "
        "the fewest percentage points lost in system C to the most.",
        "",
        "| Model | Kind | B: situation only, percentage points lost "
        "| C: plus success chances, percentage points lost "
        "| D: plus win probabilities, percentage points lost | Seconds per call "
        "| Cost per 1,000 calls "
        "| Energy per 1,000 decisions, Wh | Energy above idle per 1,000 decisions, Wh |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda r: c_order(r["figs"]["components"])):
        f = r["figs"]
        lines.append(
            f"| {r['name']} | {r['kind']} | {cell(f['none'])} | {cell(f['components'])} "
            f"| {cell(f['full'])} | {r['secs']:.1f} | {cost_cell(r)} | {energy_cells(r)} |"
        )
    lines += [
        "",
        "## Table 2. Choosers that use no language model",
        "",
        "| Chooser | Percentage points lost | Plays |",
        "|---|---|---|",
    ]
    for name, value, n in chooser_rows:
        lines.append(f"| {name} | {sc.f2(value)} | {n} |")
    lines += [
        "",
        "## Table 3. Language models on the 100 between plays",
        "",
        "Only these models answered the between plays, in the usual order of the actions. "
        "The rows run from the fewest percentage points lost in system C to the most.",
        "",
        "| Model | B: situation only, percentage points lost "
        "| C: plus success chances, percentage points lost "
        "| D: plus win probabilities, percentage points lost |",
        "|---|---|---|---|",
    ]
    for name, figs in sorted(between, key=lambda item: c_order(item[1]["components"])):
        lines.append(
            f"| {name} | {cell(figs['none'])} | {cell(figs['components'])} "
            f"| {cell(figs['full'])} |"
        )
    lines += [
        "",
        "## Table 4. Choosers that use no language model, on the 100 between plays",
        "",
        "| Chooser | Percentage points lost | Plays |",
        "|---|---|---|",
    ]
    for name, value, n in between_rows:
        lines.append(f"| {name} | {sc.f2(value)} | {n} |")
    lines += [
        "",
        "## Notes",
        "",
        "- A valid reply names an offered action in the requested form. A model's figure "
        "averages its valid replies over three runs with different random seeds. "
        "Nimble, the Tev1 models and their base models score each prompt once, so their "
        "figures have one value per play.",
        "- The reliability test here comes before the Holm adjustment, a correction for "
        "running many tests at once. A model+system is reliable if, and only if, its p-value "
        "after the adjustment is under 0.025; a bold figure is necessary for that, not "
        "sufficient. The verdicts after the adjustment, over the "
        f"{len(rm.model_systems())} model+systems still in the "
        "study, are in `results/real_mix_scores.md`, Table 4. System H, a benchmark, is shown "
        "there for reference, with no test (study log entry 64).",
        "- Every prompt here lists trying for a first down first. Ministral 8B in system C "
        "passes here. It fails after the Holm adjustment over the plain figures, and with the "
        "order of the actions balanced before re-averaging (study log entries 19 and 26).",
        "- Seconds per call are wall-clock times on different servers, so they compare only "
        "roughly.",
        "- A monitor read the card's power once a second, so energy exists only for the "
        "Colab runs. Gemma 4 26B A4B with 4-bit weights ran on an A100 card, and Nimble, the "
        "Tev1 models and their base models on an L4. OpenRouter reports no energy. Idle is the power the card "
        "draws while it holds the model in memory but makes no decisions. Energy above idle "
        "leaves that out, so it is the extra energy the decisions themselves cost.",
        "- The Colab row of Gemma 4 26B A4B runs the same model with 4-bit weights, so the "
        "findings count Gemma 4 26B A4B once.",
        "- Qwen 2.5 7B's figures come from its run on Colab, because OpenRouter answered too "
        f"few of its calls. Nimble's Colab time cost about ${nimble_cost:.3f} per 1,000 "
        "decisions.",
        "- The coaches' figure covers only the plays where the coach's real choice was one "
        "of the offered actions.",
        "- Llama 3.2 1B left the study, because its choices follow its random seed rather "
        "than the play.",
        "- The full figures, with their 95% ranges, are in `results/scores_200.md`, "
        "`results/nimble_scores.md`, `results/tev1_scores.md` and "
        "`results/rules_2026_score.md`. Every model reply is "
        "a row of `results/all_replies.csv`.",
    ]
    return "\n".join(lines) + "\n"


def build():
    rows, key, games, by_order = language_models()
    return report(
        rows, choosers(key, games), between_models(by_order), between_choosers()
    )


def main():
    OUT_MD.write_text(build(), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
