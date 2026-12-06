"""How often do the small models take the action with the most expected points?

Condition C gives the model Condition B's prompt plus each action's expected points (Lu Zhu's
EP v0.1). Expected points alone, the benchmark that always takes the action with the most
expected points, sets the line to compare against. This check counts, for each
small model, the share of its valid replies that take that same action:

    1. in Condition C, where the prompt shows the expected points;
    2. in Condition B, the same prompt without them, as the comparison.

It counts every designed order of the actions, as the paper's figures do (usual and reversed for
two actions; usual and both rotations for three), and only valid replies. Beside each share it
gives the model's Condition C figure from score_equal_weights.py, so a share near 100% can be
read against the figure of expected points alone. Joseph Catanzarite asked for this repo script
on 29 November 2026 (study log entry 75); the finding goes in the paper's Discussion.

    python equal_weights/condition_c_copying.py [--plays 449]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_equal_weights as ew  # noqa: E402

srm, sc = ew.srm, ew.sc
OUT_MD = srm.RESULTS / "condition_c_copying.md"
CONDITIONS = (("components", "Condition B"), ("risk_no_labels", "Condition C"))
NEAR_ALWAYS = 0.99  # the share the summary sentence counts as "nearly always"


def top_share(orders, top, n_actions, model, cond):
    """(valid replies that take the top expected-points action, valid replies) for one
    model+condition, over the orders the design asks for on each play."""
    missing = sorted({r["case_id"] for rows in orders.values() for r in rows
                      if r["model_id"] == model and r["condition"] == cond
                      and (r["case_id"] not in top or r["case_id"] not in n_actions)})
    if missing:
        raise ValueError(f"no expected points or action count for {missing[:5]}")
    hits = valid = 0
    for order, rows in orders.items():
        for r in rows:
            if (
                r["model_id"] == model
                and r["condition"] == cond
                and r["outcome"] == "ok"
                and order in srm.sb.orders_of(n_actions[r["case_id"]])
            ):
                valid += 1
                hits += r["chosen"] == top[r["case_id"]]
    if not valid:
        raise ValueError(f"{model} has no valid reply in {cond}")
    return hits, valid


def copying_rows(sources, values, top, info):
    """One row per small model: its shares in Conditions B and C and its Condition C figure."""
    n_actions, kinds_of = info[0], info[1]
    rows = []
    for model in ew.small_models():
        shares = {c: top_share(sources[c], top, n_actions, model, c) for c, _ in CONDITIONS}
        rows.append(
            {
                "model": sc.NAMES[model],
                "shares": shares,
                "figure_c": ew.equal_weight_figure(values[(model, "risk_no_labels")][0], kinds_of),
            }
        )
    return rows


def ep_alone_figure(key, top, kinds_of):
    """The expected-points-alone benchmark's figure, from the same answer key."""
    return ew.equal_weight_figure({c: key[c]["deficit"][top[c]] for c in key}, kinds_of)


def pct(hits_valid):
    hits, valid = hits_valid
    return f"{hits / valid:.1%}"


def page(rows, ep_alone, plays=300):
    scores_page = ew.results_path(ew.OUT_MD, plays).name
    near = [r for r in rows if r["shares"]["risk_no_labels"][0]
            / r["shares"]["risk_no_labels"][1] >= NEAR_ALWAYS]
    lines = [
        "# Condition C: how often the small models take the action with the most expected points",
        "",
        "Written by [`equal_weights/condition_c_copying.py`](../equal_weights/condition_c_copying.py) "
        "(study log entry 75). Do not edit by hand.",
        "",
        "Condition C gives the model Condition B's prompt plus each action's expected points. "
        f"Expected points alone, the benchmark that always takes the action with the most expected "
        f"points, gives up {ep_alone:.2f} points of win probability per play. The table gives the "
        "share of each small model's valid replies that take that same action, in Condition B "
        "(no expected points in the prompt) and in Condition C. The shares count every designed "
        "order of the actions, as the paper's figures do, and each valid reply counts once, so a "
        "three-action play, shown in three orders, weighs more than a two-action play. The last "
        "column is the model's Condition "
        f"C figure from [`{scores_page}`]({scores_page}), in points of win "
        "probability given up per play.",
        "",
        "| Small model | Condition B: share taking the top expected-points action | Condition C: "
        "share taking it | Valid replies in Condition C | Condition C figure |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        b, c = r["shares"]["components"], r["shares"]["risk_no_labels"]
        lines.append(f"| {r['model']} | {pct(b)} | {pct(c)} | {c[1]:,} | {r['figure_c']:.2f} |")
    lines += [
        "",
        f"{len(near)} of the {len(rows)} small models take the top expected-points action in "
        f"{NEAR_ALWAYS:.0%} or more of their valid replies in Condition C: "
        + "; ".join(r["model"] for r in near)
        + ". A model that always took it would give up the same "
        f"{ep_alone:.2f} as expected points alone.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    plays = ew.plays_option(__doc__.split("\n")[0], argv)
    key, info, sources = ew.load(plays)
    values = ew.all_values(sources, info)
    top = ew.sg.top_expected_points()
    text = page(
        copying_rows(sources, values, top, info), ep_alone_figure(key, top, info[1]), plays
    )
    out = ew.results_path(OUT_MD, plays)
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
