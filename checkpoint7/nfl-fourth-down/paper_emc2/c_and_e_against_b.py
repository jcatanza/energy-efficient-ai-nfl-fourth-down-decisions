"""Condition C against B (the expected points added) and E against B (the heuristic rules added), ten small
models, 449 plays, every play the same. Saved replies only, no model calls. Same method as the H2 comparisons: paired by
play, 100,000 bootstrap samples drawn within each kind of play, two-sided p-values, Holm. Prints Holm over the 20 tests as
one family (as H2 counts its 40 tests in one family) and Holm over each set of ten.

    python paper_emc2/c_and_e_against_b.py        (writes results/emc2_c_and_e_against_b_449.md)

The paper uses Holm over the 20 tests (study log entry 82). e_against_d.py uses test() for Condition E against D.
"""
import sys
from pathlib import Path

import numpy as np

STUDY = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(STUDY / 'equal_weights'), str(STUDY)]
import score_equal_weights as ew  # noqa: E402
from printed_page import Page  # noqa: E402

key, info, sources = ew.load(449)
kinds = info[1]
V = ew.all_values(sources, info)
L = {'A': 'none', 'B': 'components', 'C': 'risk_no_labels', 'D': 'heuristics_b', 'E': 'heuristics_c'}


def test(m, a, b, n=100000):
    """Loss in a minus loss in b (positive: b gives up less), its 95% range and two-sided p-value."""
    X, Y = V[(m, L[a])][0], V[(m, L[b])][0]
    cs = sorted(set(X) & set(Y))
    rng = np.random.default_rng(20261203)
    f, p0 = np.zeros(n), 0.0
    for k in ew.KINDS:
        v = np.array([X[c] - Y[c] for c in cs if kinds[c] == k])
        p0 += v.sum() / len(cs)
        f += v[rng.integers(0, len(v), (n, len(v)), dtype=np.int32)].sum(1) / len(cs)
    null = f - p0
    p = min(1, 2 * (min((null <= p0).sum(), (null >= p0).sum()) + 1) / (n + 1))
    lo, hi = np.quantile(f, [.025, .975])
    return p0, 2 * p0 - hi, 2 * p0 - lo, p, len(cs), np.mean(list(X[c] for c in cs)), np.mean(list(Y[c] for c in cs))


def main():
    page = Page("Conditions C and E against Condition B, 449 plays",
                "Written by `paper_emc2/c_and_e_against_b.py` (study log entry 82) from the saved replies, with no model "
                "calls; the method is in its docstring. It backs the Results paragraph that compares Conditions C and E "
                "with Condition B, where the paper uses Holm over the 20 tests.")
    rows = [(a, b, m, *test(m, a, b)) for a, b in (('B', 'C'), ('B', 'E')) for m in ew.small_models()]
    q20 = list(ew.holm(r[6] for r in rows))
    q10 = list(ew.holm(r[6] for r in rows[:10])) + list(ew.holm(r[6] for r in rows[10:]))
    for i, (r, h20, h10) in enumerate(zip(rows, q20, q10)):
        if i % 10 == 0:
            page.say(f"\nloss in {r[0]} minus loss in {r[1]} (positive: {r[1]} gives up less); plays, mean {r[0]}, mean {r[1]}")
        a, b, m, d, lo, hi, p, n, ma, mb = r
        page.say(f"  {ew.sc.NAMES[m]:34s} {d:+.3f} ({lo:+.3f} to {hi:+.3f})  Holm 20: {h20:.4f}{' *' if h20 < .05 else '  '}"
                 f"  Holm 10: {h10:.4f}{' *' if h10 < .05 else '  '}  {n} {ma:.3f} {mb:.3f}")
    page.write("emc2_c_and_e_against_b_449.md")


if __name__ == "__main__":  # e_against_d.py imports test() without writing this page
    main()
