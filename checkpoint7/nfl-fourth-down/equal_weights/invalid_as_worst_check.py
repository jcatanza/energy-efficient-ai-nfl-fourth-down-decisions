"""Invalid replies scored as the worst action, under the paper's design (study log entry 74).

Every figure of score_equal_weights.py and of Lu Zhu's H2 analysis uses valid replies only: an
empty or malformed reply is left out. A model that often fails to answer could then look better
than it is. This check gives each invalid reply the win probability that its play's worst
offered action gives up (score_trial's "worst_pp") and recomputes the paper's three families.
It then does the same with a milder score, a random action: the mean of what the play's offered
actions give up, as if the coach picked one at random. The families are these:

    1. the reliability test over the 54 model+conditions (score_equal_weights.py);
    2. H1's 20 non-inferiority tests, small models in Condition B against each large model in
       Large Models Baseline 2 (score_equal_weights.py);
    3. H2's 40 comparisons, Conditions B to E each against Condition A, with Lu's method
       (her seeds, her batches, her two-sided null-centred p-value; game_sampling_check.py).

Everything else is the paper's design: every play counting the same (study log entry 81), but
each kind one third in H2, as in Lu's files; every order for the small models, the usual order
for the large models, 100,000 play-by-play redraws, the plus-one correction and a bar of 0.05
after Holm. For H2 the check first repeats Lu's published p-values from the valid replies, to
show that it computes what she computed.

For example, a play offers a try for a first down (0 given up), a field goal (1.8) and a punt
(4.0). A valid reply that picks the field goal scores 1.8. An empty reply is left out of the
paper's figures; here it scores 4.0, the most that play can cost.

A play left out for lack of a valid reply in one order gets a value here, because its invalid
replies now count. So a row can hold more plays in the check than in the paper.

A call error is a failed request, not a reply, so it stops the check rather than count against
the model (as in real_mix/invalid_as_worst.py).

The worst-action score is a bound only for the reliability test: a verdict that survives it
survives any milder score. In H1 and H2 it moves both sides of a difference, so there it is a
check, not a bound.

    python equal_weights/invalid_as_worst_check.py

It writes results/invalid_as_worst_equal_weights.md. With --plays 449 it takes all 449 plays and
Lu's files in plays_449/, and writes results/invalid_as_worst_equal_weights_449.md (study log
entry 80).
"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "real_mix"))

import game_sampling_check as gs  # noqa: E402
import score_equal_weights as ew  # noqa: E402

srm, sc = ew.srm, ew.sc
OUT_MD = srm.RESULTS / "invalid_as_worst_equal_weights.md"
COMPARISONS = {
    "B-A": "components",
    "C-A": "risk_no_labels",
    "D-A": "heuristics_b",
    "E-A": "heuristics_c",
}


# ---------------------------------------------------------------- the data, both ways


RULES = ("worst", "random")
RULE_NAMES = {"worst": "invalid as the worst action", "random": "invalid as a random action"}
OUTCOME_NAMES = {"empty": "empty", "not_json": "malformed (not JSON)"}


def rescore(rows, value_of):
    """The same scored rows, with each invalid reply given value_of(row) as its score."""
    errors = sum(1 for r in rows if r["outcome"] == "call_error")
    if errors:
        raise ValueError(f"{errors} call errors: resend them before this check")
    return [
        r
        if r["outcome"] == "ok"
        else {**r, "outcome": "ok", "chosen": None, "deficit_pp": value_of(r), "match": False}
        for r in rows
    ]


def rescored_sources(sources, key, rule):
    """The same sources, each invalid reply scored by the rule: "worst" gives the play's worst
    offered action, "random" the mean over its offered actions.

    Conditions that share one dict of orders (none and components; heuristics_b and _c) keep
    sharing one rescored dict."""
    if rule == "worst":
        value_of = lambda r: r["worst_pp"]  # noqa: E731
    else:
        mean = {c: float(np.mean(list(k["deficit"].values()))) for c, k in key.items()}
        value_of = lambda r: mean[r["case_id"]]  # noqa: E731
    done = {}
    out = {}
    for cond, orders in sources.items():
        if id(orders) not in done:
            done[id(orders)] = {o: rescore(rows, value_of) for o, rows in orders.items()}
        out[cond] = done[id(orders)]
    return out


def outcomes_behind(sources, n_actions):
    """{(model, cond): Counter of outcomes} over the replies each row of the paper rests on:
    for a small model, each play's designed orders (usual and reversed for two actions; usual
    and both rotations for three); for a large model, the usual order.

    Some models also answered the reversed order on three-action test plays. Those replies
    enter no figure, so they are not counted here."""
    out = {}
    for model in ew.small_models():
        for cond, _ in ew.SMALL_CONDITIONS:
            out[(model, cond)] = Counter(
                r["outcome"]
                for o, rows in sources[cond].items()
                for r in rows
                if r["model_id"] == model
                and r["condition"] == cond
                and o in srm.sb.orders_of(n_actions[r["case_id"]])
            )
    for model in ew.LARGE_MODELS:
        for cond, _ in ew.LARGE_BASELINES:
            out[(model, cond)] = Counter(
                r["outcome"]
                for r in sources[cond]["usual"]
                if r["model_id"] == model and r["condition"] == cond
            )
    return out


# ---------------------------------------------------------------- H2 with Lu's method


def h2_rows(values, info, n=ew.N_REDRAWS, plays=300):
    """Lu's 40 comparisons from the given per-play values, drawn as Lu draws them.

    Each stratum lists its plays in the row order of Lu's differences_analysis.csv, so that,
    from the valid replies, her seeds give back her published p-values."""
    kinds_of = info[1]
    lu = pd.read_csv(gs.lu_files(plays)[0], encoding="utf-8-sig")
    rows = []
    for model in ew.small_models():
        frame = lu[lu["model_id"] == model]
        if frame.empty:
            raise ValueError(f"{model} has no rows in {gs.LU_PLAYS.name}")
        label = frame["model_label"].iloc[0]
        base = values[(model, "none")][0]
        for comparison, cond in COMPARISONS.items():
            treat = values[(model, cond)][0]
            cases = [c for c in frame["case_id"] if c in base and c in treat]
            diffs = {c: treat[c] - base[c] for c in cases}
            observed = ew.kind_thirds_figure(diffs, kinds_of)
            strata = [
                np.array([diffs[c] for c in cases if kinds_of[c] == k]) for k in ew.KINDS
            ]
            samples = gs.lu_play_redraws(strata, n, gs.lu_seed(model, label, comparison, "play"))
            rows.append(
                dict(
                    name=f"{sc.NAMES[model]}, Condition {comparison[0]} minus A",
                    model=model,
                    comparison=comparison,
                    plays=len(cases),
                    point=observed,
                    range=gs.basic_range(samples, observed),
                    p=gs.lu_p(samples, observed),
                )
            )
    for r, q in zip(rows, ew.holm(r["p"] for r in rows)):
        r["q"] = q
        r["passes"] = q < ew.ALPHA
    return rows


def lu_gap(rows, plays=300):
    """The largest gap between these p-values and Lu's published ones."""
    pub = pd.read_csv(gs.lu_files(plays)[1], encoding="utf-8-sig", dtype={"bootstrap_seed": str})
    published = {
        (m, c): float(p) for m, c, p in zip(pub["model_id"], pub["comparison"], pub["p_value_bootstrap"])
    }
    return max(abs(r["p"] - published[(r["model"], r["comparison"])]) for r in rows)


# ---------------------------------------------------------------- the page

VERSIONS = ("valid",) + RULES


def verdict(passes):
    return "yes" if passes else "no"


def aligned(by_version, key):
    """[(valid row, worst row, random row)] for one family, matched by key."""
    maps = {v: {key(r): r for r in rows} for v, rows in by_version.items()}
    keys = [key(r) for r in by_version["valid"]]
    for v in VERSIONS:
        if set(maps[v]) != set(keys):
            raise ValueError(f"the {v} rows do not hold the same tests as the paper")
    return [tuple(maps[v][k] for v in VERSIONS) for k in keys]


def changed(rows, rule):
    i = VERSIONS.index(rule)
    return [r for r in rows if r[0]["passes"] != r[i]["passes"]]


def summary_line(family, rows):
    cells = [str(sum(r[0]["passes"] for r in rows))]
    for rule in RULES:
        i = VERSIONS.index(rule)
        cells += [str(sum(r[i]["passes"] for r in rows)), str(len(changed(rows, rule)))]
    return f"| {family} | {len(rows)} | " + " | ".join(cells) + " |"


def cell(r):
    lo, hi = r["range"] if "range" in r else (r["lo"], r["hi"])
    f = ".2f" if "cond" in r else "+.2f"
    return f"{r['point']:{f}} ({lo:{f}} to {hi:{f}})"


def page(s):
    kinds = Counter()
    for c in s["outcomes"].values():
        kinds.update({k: v for k, v in c.items() if k != "ok"})
    total = sum(sum(c.values()) for c in s["outcomes"].values())
    invalid = sum(kinds.values())
    families = (
        ("Reliability test", s["rel"]),
        ("H1 (non-inferiority against each large model)", s["h1"]),
        ("H2 (Lu's 40 comparisons against Condition A)", s["h2"]),
    )
    out = [
        "# Invalid replies scored as the worst action, under the paper's design",
        "",
        "Written by `equal_weights/invalid_as_worst_check.py` (study log entries "
        f"{'74' if s['plays'] == 300 else '80'} and 81); the method is "
        "in its docstring. Each figure is the win probability given up per play, in percentage "
        "points, every play counting the same (each kind one third in H2, as in Lu's files), and "
        "every order for the small models. "
        f"Each family uses {s['n']:,} play-by-play redraws and a bar of 0.05 after "
        "Holm.",
        "",
        f"Behind the 54 model+conditions lie {total:,} replies; {invalid:,} of them are invalid "
        f"({invalid / total:.2%}): "
        + ", ".join(f"{v:,} {OUTCOME_NAMES.get(k, k)}" for k, v in sorted(kinds.items()))
        + ". The paper leaves them out. Here each invalid reply scores first what its play's "
        "worst offered action gives up, then the mean over its offered actions (a random "
        "action).",
        "",
        "H2's p-values computed here from the valid replies differ from Lu's published ones by "
        f"at most {s['gap']:.1e}.",
        "",
        "| Family | Statistical tests | Pass, valid replies only | Pass, invalid as worst "
        "| Verdicts that change | Pass, invalid as a random action | Verdicts that change |",
        "|---|---|---|---|---|---|---|",
        *[summary_line(name, rows) for name, rows in families],
        "",
    ]
    for rule in RULES:
        names = [sc.NAMES[m] for m, ok in s["matches"][rule].items() if ok]
        out.append(
            f"H1, {RULE_NAMES[rule]}: matches both large models: {', '.join(names) or 'none'}."
        )
    out.append("")
    moved = [
        (name, r) for name, rows in families for r in rows
        if any(r[0]["passes"] != x["passes"] for x in r[1:])
    ]
    if moved:
        out += [
            "Tests whose verdict changes under either score:",
            "",
            "| Family | Test | Valid only (95% range) | Adjusted p | Invalid as worst "
            "| Adjusted p | Invalid as a random action | Adjusted p |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for name, r in moved:
            out.append(
                f"| {name} | {r[0]['name']} | "
                + " | ".join(f"{cell(x)} | {ew.p_text(x['q'])}" for x in r)
                + " |"
            )
        out.append("")
    else:
        out += ["No verdict changes in any family.", ""]
    out += [
        "## The reliability test, row by row",
        "",
        "\"Plays\" counts the plays with a value: valid replies only, then with invalid replies "
        "scored. \"Under 1.0\" gives the verdict after Holm over 54: valid only / invalid as "
        "worst / invalid as a random action.",
        "",
        "| Model | Condition | Valid replies | Plays | Valid only (95% range) "
        "| Invalid as worst (95% range) | Invalid as a random action (95% range) | Under 1.0 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in s["rel"]:
        b = r[0]
        c = s["outcomes"][(b["model"], b["cond"])]
        n_all = sum(c.values())
        out.append(
            f"| {sc.NAMES[b['model']]} | {ew.label_of(b['model'], b['cond'])} "
            f"| {c['ok']:,} of {n_all:,} ({c['ok'] / n_all:.1%}) | {b['plays']} / {r[1]['plays']} "
            f"| {cell(b)} | {cell(r[1])} | {cell(r[2])} "
            f"| {' / '.join(verdict(x['passes']) for x in r)} |"
        )
    out += [
        "",
        "The worst-action score is a bound for the reliability test: a verdict that survives it "
        "survives any milder score for invalid replies. In H1 and H2 a score moves both sides of "
        "a difference, so there it is a check, not a bound.",
    ]
    return "\n".join(out) + "\n"


def scores(n=ew.N_REDRAWS, plays=300, extra=None):
    key, info, sources = ew.load(plays, extra)
    values = {"valid": ew.all_values(sources, info)}
    for rule in RULES:
        values[rule] = ew.all_values(rescored_sources(sources, key, rule), info)
    rel = {v: ew.reliability_rows(values[v], info, n) for v in VERSIONS}
    h1 = {v: ew.h1_rows(values[v], info, n) for v in VERSIONS}
    h2 = {v: h2_rows(values[v], info, n, plays) for v in VERSIONS}
    for v in VERSIONS:
        for r in rel[v]:
            r["name"] = f"{sc.NAMES[r['model']]}, {ew.label_of(r['model'], r['cond'])}"
        for r in h1[v]:
            r["name"] = f"{sc.NAMES[r['model']]} minus {sc.NAMES[r['large']]}"
    return dict(
        rel=aligned(rel, lambda r: (r["model"], r["cond"])),
        h1=aligned(h1, lambda r: (r["model"], r["large"])),
        h2=aligned(h2, lambda r: (r["model"], r["comparison"])),
        outcomes=outcomes_behind(sources, info[0]),
        matches={rule: ew.h1_matches(h1[rule]) for rule in RULES},
        gap=lu_gap(h2["valid"], plays),
        n=n,
        plays=plays,
    )


def main(argv=None):
    plays = ew.plays_option(__doc__.split("\n")[0], argv)
    out = ew.results_path(OUT_MD, plays)
    out.write_text(page(scores(plays=plays)), encoding="utf-8")
    print(f"wrote {out.relative_to(ew.STUDY)}")


if __name__ == "__main__":
    main()
