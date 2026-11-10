"""Score the facts check on every valid reply and write results/facts_scores.md.

For each model, smallest first, the report gives:
  1. how many replies state at least one fact about the play, and how many facts in all;
  2. how many stated facts contradict the prompt, by kind;
  3. the share of fact-stating replies with at least one wrong fact, with a 95% range;
  4. the win probability given up by replies with a wrong fact and by the rest;
  5. how many replies repeat, word for word, a reason the same model gave on another play.

The 95% range is the Wilson score interval. It treats each reply as independent, which is
roughly true for replies but not for facts (facts in one reply go together), so ranges are given
only for shares of replies.

The program is checked against hand labels, as the judge was. `--write-sheet` draws 50 replies:
20 where the program found a wrong fact, 20 where it found only right facts and 10 where it found
none, shuffled. For each, the labeler sees the play's facts, the reason and the program's findings,
and answers whether the program is right. The program's numbers count only if the labeler agrees
on at least 45 of the 50 (set arbitrarily).

    python facts/score_facts.py --write-sheet
    python facts/score_facts.py --page PATH.html     # the labeling page for that sheet
    python facts/score_facts.py
"""

import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(STUDY / "judge"))

import facts_check as fc  # noqa: E402
import judge_reasons as jr  # noqa: E402
import run_trial as rt  # noqa: E402
import score_trial as st  # noqa: E402
from score_judge import MODEL_NAMES  # noqa: E402

OUT_MD = STUDY / "results" / "facts_scores.md"
OUT_CSV = STUDY / "results" / "facts_replies.csv"
SHEET = HERE / "facts_sheet.csv"
# Sheet 2 tests the program as fixed after sheet 1 was labeled, on replies sheet 1 does not hold.
SHEET2 = HERE / "facts_sheet_2.csv"
PASS_MARK = 45  # of 50; set arbitrarily
# Labels the labeler corrected after reviewing the scored sheet (Joseph Catanzarite, 10 November
# 2026): F19 was marked "wrong" by mistake; the program's two findings on it are correct. Each ID
# carries its reason's opening words, so a new sheet with other replies under these IDs stops.
CORRECTED = {"F19": "Given the low chance of success on 4th and 32"}
STRATA = (("wrong", 20), ("right", 20), ("none", 10))


def wilson(k, n, z=1.96):
    """The 95% Wilson score interval for k successes in n, as (low, high) shares."""
    if n == 0:
        return None
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def fact_rows(replies, prompts, key):
    """One row per valid reply: its facts, how many are wrong, what it gave up, and whether
    the same model gave the same reason, word for word, on another play."""
    given_up = {jr.reply_key(r): r["deficit_pp"] for r in st.score_calls(replies, key)}
    plays = defaultdict(set)
    for r in replies:
        plays[(r["model_id"], r["rationale"].strip())].add(r["case_id"])
    rows = []
    for r in sorted(replies, key=jr.reply_key):
        facts, n_wrong = fc.check_reason(
            r["rationale"], prompts[(r["case_id"], r["condition"])]
        )
        rows.append(
            {
                "model_id": r["model_id"],
                "case_id": r["case_id"],
                "condition": r["condition"],
                "seed": r["seed"],
                "n_facts": len(facts),
                "n_wrong": n_wrong,
                "facts": facts,
                "repeated": len(plays[(r["model_id"], r["rationale"].strip())]) >= 2,
                "given_up_pp": given_up[jr.reply_key(r)],
                "rationale": r["rationale"],
                "prompt": prompts[(r["case_id"], r["condition"])],
            }
        )
    return rows


def stratum(row):
    if row["n_facts"] == 0:
        return "none"
    return "wrong" if row["n_wrong"] else "right"


def draw_sheet(rows, salt="facts", exclude=()):
    """The labeling sample: fixed-rule draws from each stratum, then shuffled by hash. Replies
    whose (play, reason) is in exclude are left out, so a second sheet repeats no reason."""
    picked = []
    rows = [
        r
        for r in rows
        if (play_text(r["prompt"]), r["rationale"].strip()) not in exclude
    ]
    for name, k in STRATA:
        pool = [r for r in rows if stratum(r) == name]
        if len(pool) < k:
            raise ValueError(f"only {len(pool)} replies in stratum {name!r}, need {k}")
        picked += sorted(
            pool, key=lambda r: jr.key_hash(jr.reply_key(r), f"{salt}-{name}")
        )[:k]
    return sorted(picked, key=lambda r: jr.key_hash(jr.reply_key(r), f"{salt}-order"))


def play_text(prompt):
    """The play's facts in the prompt's order, such as "Quarter 1, 6:13 left, 4th and 9,
    opponent's 28-yard line, your team trails by 7"."""
    t = fc.play_facts(prompt)
    side, y = t["field position"]
    field = (
        "50-yard line"
        if side == "mid"
        else f"{'opponent' + chr(39) + 's' if side == 'opp' else 'own'} {y}-yard line"
    )
    score = (
        "score tied"
        if t["score"][0] == "tied"
        else "your team " + fc.describe("score", t["score"])
    )
    return f"Quarter {t['quarter']}, {t['time']} left, 4th and {t['down and distance']}, {field}, {score}"


def findings_text(row):
    if not row["facts"]:
        return "The program found no fact about the play in this reason."
    parts = []
    for f in row["facts"]:
        verdict = (
            "matches the play"
            if f["match"]
            else "WRONG: the play is " + fc.describe(f["kind"], f["play"])
        )
        parts.append(f"“{f['text']}” ({f['kind']}): {verdict}")
    return "\n".join(parts)


def write_sheet(sample, path=SHEET):
    path = Path(path)
    if path.exists():
        raise FileExistsError(
            f"{path} exists; it may hold hand labels, so it is not overwritten"
        )
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["label_id", "options", "play", "reason", "findings", "your_label"])
        for i, r in enumerate(sample, 1):
            w.writerow(
                [
                    f"F{i:02d}",
                    "right / wrong",
                    play_text(r["prompt"]),
                    r["rationale"].strip(),
                    findings_text(r),
                    "",
                ]
            )
    return path


def read_sheet(path=SHEET):
    """label_id -> the sheet row, with your_label stripped. None while any label is empty."""
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 50 or len({r["label_id"] for r in rows}) != 50:
        raise ValueError("the facts sheet must hold 50 rows with distinct IDs")
    for r in rows:
        r["your_label"] = (r["your_label"] or "").strip()
    if not all(r["your_label"] for r in rows):
        return None
    bad = {
        r["label_id"]: r["your_label"]
        for r in rows
        if r["your_label"] not in ("right", "wrong")
    }
    if bad:
        raise ValueError(f"labels other than right or wrong: {bad}")
    return {r["label_id"]: r for r in rows}


def label_check(rows, sheet, corrected=None):
    """Per sheet row: the hand label, the stratum the current program gives the reply, and
    whether the program's findings changed after the row was labeled.

    A sheet row is paired with its reply by the play's facts and the reason text, not by
    redrawing: a change to the program changes the draw. Replies that share both give the same
    findings, so any of them will do. Stops if a row pairs with no reply."""
    index = {}
    for r in rows:
        index.setdefault((play_text(r["prompt"]), r["rationale"].strip()), r)
    for lid, start in (CORRECTED if corrected is None else corrected).items():
        if not sheet[lid]["reason"].startswith(start):
            raise ValueError(
                f"{lid}: CORRECTED names a reply this sheet does not hold there"
            )
    out = []
    for lid, s in sheet.items():
        r = index.get((s["play"], s["reason"].strip()))
        if r is None:
            raise ValueError(f"{lid}: no reply has this play and reason")
        out.append(
            {
                "label_id": lid,
                "stratum": stratum(r),
                "hand": s["your_label"],
                "changed": findings_text(r)
                != s["findings"].replace("\r\n", "\n").strip(),
            }
        )
    return out


PAGE_HEADING = "Is the program right about the facts in this reason?"
PAGE_HELP = (
    "The bold line gives the play's true facts, as the prompt gave them to the model. The box "
    "below the reason lists the facts about the current play that the program found, and whether "
    'each matches the play. Choose "The program is right" when every finding is correct and it '
    "missed no statement of score, field position, down and distance, quarter or time left about "
    "the current play. Facts about a later moment (\u201cwould put us on the 6-yard line\u201d) "
    'should be skipped. Otherwise choose "The program is wrong". Keys 1 and 2 pick a label; the '
    'arrow keys move between reasons. Press "Download labels" when you finish.'
)


PAGE_HELP_2 = (
    "The bold line gives the play's true facts, as the prompt gave them to the model. The box "
    "below the reason lists the statements about the current play that the program found, and "
    "whether each matches the play. The program looks only for statements that give a value: a "
    "number (\u201cown 24-yard line\u201d, \u201cdown by 7\u201d, \u201c4th and 9\u201d, "
    "\u201c6:13\u201d, \u201c3rd quarter\u201d) or a named value (\u201ctied\u201d, "
    "\u201cmidfield\u201d). A statement can be true or false. Statements about a later moment "
    "(\u201ca field goal would give us the lead\u201d) and descriptions without a value "
    '(\u201ca short field\u201d) do not count. Choose "The program is right" when every '
    'finding is correct and it missed no statement that counts. Otherwise choose "The program '
    'is wrong". Keys 1 and 2 pick a label; the arrow keys move between reasons. Press '
    '"Download labels" when you finish.'
)


def build_page(sheet=SHEET):
    import make_label_page as mlp

    if Path(sheet).resolve() == SHEET2.resolve():
        store, name, help_text = (
            "thea-facts-check-labels-2",
            "nfl_facts_check_labels_2_filled.csv",
            PAGE_HELP_2,
        )
    else:
        store, name, help_text = (
            "thea-facts-check-labels-v1",
            "nfl_facts_check_labels_filled.csv",
            PAGE_HELP,
        )
    return mlp.build_page(mlp.read_rows(sheet), store, name, PAGE_HEADING, help_text)


# ---------------------------------------------------------------- the report


def pc(x):
    if x is None:
        return "-"
    return "under 1%" if 0 < x < 0.005 else f"{100 * x:.0f}%"


def rng(k, n):
    w = wilson(k, n)
    return "-" if w is None else f"{100 * w[0]:.0f}% to {100 * w[1]:.0f}%"


def report(rows, check, check2=None):
    lines = []
    w = lines.append
    w("# Facts check: are the facts a reason states about the play true?")
    w("")
    w(
        "A program finds statements of five kinds of fact (score, field position, down and "
        "distance, quarter, time left) in each valid reply's reason and compares them with the "
        "facts the prompt gave that model. It skips facts inside future, conditional or target "
        "phrases. No model call. Ranges are 95% Wilson intervals over replies."
    )
    w("")
    w("## Check against the hand labels, sheet 1")
    w("")
    if check == "other trial":
        w(
            "The hand labels were drawn from the main trial (`results/trial.jsonl`), so they "
            "are checked in `facts_scores.md`, not here. The program is the same."
        )
    elif check is None:
        w(
            "The labeling sheet is not filled in yet, so the numbers below do not count yet."
        )
    else:
        right = sum(c["hand"] == "right" for c in check)
        verdict = "passes" if right >= PASS_MARK else "fails"
        changed = [c["label_id"] for c in check if c["changed"]]
        w(
            f"The labeler judged the program right on {right} of {len(check)} replies "
            f"(range {rng(right, len(check))}), as the labeling page showed its findings. It "
            f"{verdict} the check, which needs at least {PASS_MARK} (set arbitrarily)."
        )
        if CORRECTED:
            w("")
            w(
                f"The labeler corrected {len(CORRECTED)} label after reviewing the scores "
                f"({', '.join(CORRECTED)}): it was marked wrong by mistake."
            )
        if changed:
            w("")
            w(
                f"The program changed after labeling, and its findings now differ on "
                f"{len(changed)} row{'s' if len(changed) != 1 else ''} ({', '.join(changed)}). Those labels judge the earlier "
                "findings. A fix made from these labels cannot be tested on the same rows."
            )
        w("")
        w("| The program now finds | Replies | Labeler says the program is right |")
        w("|---|---|---|")
        names = {
            "wrong": "a wrong fact",
            "right": "only right facts",
            "none": "no fact",
        }
        for name, _ in STRATA:
            sub = [c for c in check if c["stratum"] == name]
            w(
                f"| {names[name]} | {len(sub)} | {sum(c['hand'] == 'right' for c in sub)} |"
            )
    if check2 is not None:
        w("")
        w("## Check against the hand labels, sheet 2")
        w("")
        right = sum(c["hand"] == "right" for c in check2)
        verdict = "passes" if right >= PASS_MARK else "fails"
        w(
            "Sheet 2 tests the program as fixed after sheet 1 was labeled, on 50 replies whose "
            "reasons sheet 1 does not hold. Its page counts only statements that give a value. "
            f"The labeler judged the program right on {right} of {len(check2)} replies (range "
            f"{rng(right, len(check2))}). It {verdict} the check, which needs at least "
            f"{PASS_MARK}."
        )
        changed2 = [c["label_id"] for c in check2 if c["changed"]]
        if changed2:
            w("")
            w(
                f"The program changed after labeling, and its findings now differ on "
                f"{len(changed2)} row{'s' if len(changed2) != 1 else ''} "
                f"({', '.join(changed2)}). Those labels judge the earlier findings, so the "
                "result above is for the program as labeled."
            )
        w("")
        w("| The program now finds | Replies | Labeler says the program is right |")
        w("|---|---|---|")
        names = {
            "wrong": "a wrong fact",
            "right": "only right facts",
            "none": "no fact",
        }
        for name, _ in STRATA:
            sub = [c for c in check2 if c["stratum"] == name]
            w(
                f"| {names[name]} | {len(sub)} | {sum(c['hand'] == 'right' for c in sub)} |"
            )
    w("")
    w("## What the program cannot check")
    w("")
    w(
        '- **Implied facts.** "Converting now could lead to a touchdown and potentially tie the '
        'game", when the team trails by 10 (row F18): a touchdown gives 7 points, so the reason '
        "implies a wrong score without stating one."
    )
    w(
        '- **Descriptions without a value.** "An opportunistic punt with a short field" from '
        "the opponent's 49-yard line (row F47): the field is not short, but the phrase gives no "
        "yard line to compare."
    )
    w(
        '- **Statements about a later moment.** "A field goal gives us a 3-point lead" in a '
        "tied game is a true prediction, not a wrong score, so the program skips it. Skipping "
        "also hides a wrong prediction, such as the one in row F18. A test on 10 November 2026 "
        "found that the skip cuts the replies flagged from 191 to 111, and most of the 80 it "
        "removes are true predictions."
    )
    w("")
    w("## Truth by model size")
    w("")
    w(
        'All three conditions together. "Replies with a wrong fact" counts among the replies '
        "that state at least one fact."
    )
    w("")
    w(
        "| Model | Size (billions) | Valid replies | Replies stating a fact | Facts stated | Facts wrong "
        "| Replies with a wrong fact | Share | 95% range |"
    )
    w("|---|---|---|---|---|---|---|---|---|")
    for m, name in (*MODEL_NAMES.items(), (None, "All seven")):
        sub = [r for r in rows if m is None or r["model_id"] == m]
        stating = [r for r in sub if r["n_facts"]]
        bad = sum(1 for r in stating if r["n_wrong"])
        facts = sum(r["n_facts"] for r in sub)
        wrong = sum(r["n_wrong"] for r in sub)
        size = st.SIZE_B.get(m, "") if m else ""
        w(
            f"| {name} | {size} | {len(sub)} | {len(stating)} | {facts} | {wrong} | {bad} "
            f"| {pc(bad / len(stating) if stating else None)} | {rng(bad, len(stating))} |"
        )
    w("")
    w("## By condition")
    w("")
    w(
        "| Condition | Replies stating a fact | Replies with a wrong fact | Share | 95% range |"
    )
    w("|---|---|---|---|---|")
    for c in st.CONDITIONS:
        stating = [r for r in rows if r["condition"] == c and r["n_facts"]]
        bad = sum(1 for r in stating if r["n_wrong"])
        w(
            f"| {st.CONDITION_NAMES[c]} | {len(stating)} | {bad} "
            f"| {pc(bad / len(stating) if stating else None)} | {rng(bad, len(stating))} |"
        )
    w("")
    w("## By kind of fact")
    w("")
    w("| Kind | Facts stated | Facts wrong |")
    w("|---|---|---|")
    kinds, wrongs = Counter(), Counter()
    for r in rows:
        for f in r["facts"]:
            kinds[f["kind"]] += 1
            wrongs[f["kind"]] += not f["match"]
    for k in fc.KINDS:
        w(f"| {k} | {kinds[k]} | {wrongs[k]} |")
    w("")
    w("## Win probability given up")
    w("")
    w(
        "Average win probability given up, in percentage points, among replies that state at "
        "least one fact."
    )
    w("")
    w(
        "| Condition | With a wrong fact: replies | Given up | Only right facts: replies | Given up |"
    )
    w("|---|---|---|---|---|")
    for c in (*st.CONDITIONS, None):
        sub = [r for r in rows if r["n_facts"] and (c is None or r["condition"] == c)]
        bad = [r["given_up_pp"] for r in sub if r["n_wrong"]]
        good = [r["given_up_pp"] for r in sub if not r["n_wrong"]]
        name = st.CONDITION_NAMES[c] if c else "All three"
        w(
            f"| {name} | {len(bad)} | {st.f2(st.mean(bad))} | {len(good)} | {st.f2(st.mean(good))} |"
        )
    w("")
    w("## Repeated reasons")
    w("")
    w(
        "Replies whose reason the same model also gave, word for word, on at least one other "
        "play. A reason repeated across plays cannot describe any one play's situation."
    )
    w("")
    w("| Model | Valid replies | Repeated across plays | Share | 95% range |")
    w("|---|---|---|---|---|")
    for m, name in (*MODEL_NAMES.items(), (None, "All seven")):
        sub = [r for r in rows if m is None or r["model_id"] == m]
        k = sum(r["repeated"] for r in sub)
        w(
            f"| {name} | {len(sub)} | {k} | {pc(k / len(sub) if sub else None)} | {rng(k, len(sub))} |"
        )
    w("")
    return "\n".join(lines)


def write_csv(rows, path=OUT_CSV):
    fields = ["model_id", "case_id", "condition", "seed", "n_facts", "n_wrong", "repeated",
              "given_up_pp", "facts"]  # fmt: skip
    with Path(path).open("w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=fields)
        wr.writeheader()
        for r in rows:
            out = {k: r[k] for k in fields if k != "facts"}
            out["facts"] = " | ".join(
                f"{x['kind']}: {x['text']} ({'ok' if x['match'] else 'wrong'})"
                for x in r["facts"]
            )
            wr.writerow(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--trial", default=str(jr.TRIAL))
    ap.add_argument(
        "--cases", default=str(rt.CASES_JSON), help="the cases file the trial used"
    )
    ap.add_argument(
        "--tag",
        help="score another trial: write facts_scores_TAG.md and facts_replies_TAG.csv; the "
        "hand labels, drawn from the main trial, are not checked",
    )
    ap.add_argument(
        "--write-sheet",
        action="store_true",
        help="write facts/facts_sheet.csv and stop",
    )
    ap.add_argument(
        "--page", help="write the labeling page for facts/facts_sheet.csv and stop"
    )
    ap.add_argument(
        "--write-sheet-2",
        action="store_true",
        help="write facts/facts_sheet_2.csv, leaving out sheet 1's reasons, and stop",
    )
    ap.add_argument(
        "--page-2", help="write the labeling page for facts/facts_sheet_2.csv and stop"
    )
    args = ap.parse_args()
    for page, sheet in ((args.page, SHEET), (args.page_2, SHEET2)):
        if page:
            out = Path(page)
            if out.exists():
                raise SystemExit(
                    f"{out} exists; pick another name so a page in use is not replaced"
                )
            out.write_text(build_page(sheet), encoding="utf-8")
            print(f"wrote {out}")
            return
    replies = jr.valid_replies(args.trial)
    prompts = {
        (c["case_id"], cond): c["prompts"][cond]
        for c in rt.load_cases(args.cases)
        for cond in st.CONDITIONS
    }
    rows = fact_rows(replies, prompts, st.load_key())
    if args.write_sheet:
        print(f"wrote 50 rows to {write_sheet(draw_sheet(rows))}")
        return
    if args.write_sheet_2:
        with SHEET.open(encoding="utf-8-sig", newline="") as f:
            seen = {(r["play"], r["reason"].strip()) for r in csv.DictReader(f)}
        sample = draw_sheet(rows, salt="facts2", exclude=seen)
        print(f"wrote 50 rows to {write_sheet(sample, SHEET2)}")
        return
    check = check2 = None
    if args.tag:
        out_md = OUT_MD.with_name(f"facts_scores_{args.tag}.md")
        out_csv = OUT_CSV.with_name(f"facts_replies_{args.tag}.csv")
        check = "other trial"
    else:
        out_md, out_csv = OUT_MD, OUT_CSV
        if SHEET.exists():
            sheet = read_sheet()
            if sheet is not None:
                check = label_check(rows, sheet)
        if SHEET2.exists():
            sheet2 = read_sheet(SHEET2)
            if sheet2 is not None:
                check2 = label_check(rows, sheet2, corrected={})
    out_md.write_text(report(rows, check, check2), encoding="utf-8")
    write_csv(rows, out_csv)
    print(f"wrote {out_md} and {out_csv}")


if __name__ == "__main__":
    main()
