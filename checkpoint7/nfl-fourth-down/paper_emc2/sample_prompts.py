"""Show one play's prompts in the five Conditions, and check that every saved reply answered a saved prompt.

    python checkpoint7/nfl-fourth-down/paper_emc2/sample_prompts.py     (writes paper_emc2/SAMPLE_PROMPTS.md)

Every prompt of Conditions A to E is saved word for word in the case files. Each play's "prompts" holds one prompt per
condition, and the files cases_reordered.json, cases_rotation2.json and cases_rotation3.json hold the same prompts with
the actions in other orders. Each saved reply records the SHA-256 checksum of the prompt it answered (prompt_sha256,
written by run_trial.py). check_replies() looks up every reply in one of the paper's five conditions. It stops on a
reply that has no saved prompt of its play and condition with that checksum. It ties a reply to its play and
condition, not to the order of its actions. The files of OTHER_PROMPTS are left out; in the files of NO_CHECKSUM,
replies without a checksum are skipped and the others are checked. Needs only the standard library.
"""

import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESULTS = STUDY / "results"
OUT = HERE / "SAMPLE_PROMPTS.md"
CASE_FOLDERS = ("cases_200", "cases_between", "cases_extra", "position")
# The paper's Conditions A to E, with their names in the saved replies (the README's table of names).
CONDITIONS = [("Condition A", "none"), ("Condition B", "components"), ("Condition C", "risk_no_labels"),
              ("Condition D", "heuristics_b"), ("Condition E", "heuristics_c")]
SAMPLE = ("cases_200/cases.json", "c02")  # the first of the 200 plays with three actions
# Reply files whose prompts are not the case files' prompts, by design: the judges' prompts quote a model's reply,
# and the reason-first trial asked for the reason before the action.
OTHER_PROMPTS = {"judge.jsonl", "judge_200.jsonl", "judge_reason_first.jsonl", "weaker_judge.jsonl",
                 "weaker_judge_all.jsonl", "trial_reason_first.jsonl"}
# Reply files that record no prompt checksum, none of them in the paper: the NLI check (nli/nli_check.py) and the
# Colab runs of Nimble and Tev1, two models outside the paper's lineup.
NO_CHECKSUM = ("nli.jsonl", "colab_nimble/", "colab_tev1/")


def checksum(text):
    """The prompt's checksum, as run_trial.py records it."""
    return hashlib.sha256(text.encode()).hexdigest()


def saved_prompts(study=STUDY):
    """The checksums of the saved prompts of each (play, condition), over every order of the actions."""
    sums = {}
    for folder in CASE_FOLDERS:
        for path in sorted((study / folder).glob("cases*.json")):
            for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
                for cond, text in case["prompts"].items():
                    sums.setdefault((case["case_id"], cond), set()).add(checksum(text))
    return sums


def check_replies(sums, results=RESULTS):
    """The number of saved replies in the five Conditions for each prompt checksum.

    Stops on a reply whose checksum belongs to no saved prompt of its play and condition, and on a reply with no
    checksum outside the files of NO_CHECKSUM.
    """
    names = {cond for _, cond in CONDITIONS}
    counts = Counter()
    for path in sorted(results.rglob("*.jsonl")):
        rel = path.relative_to(results).as_posix()
        if rel in OTHER_PROMPTS:
            continue
        with path.open(encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError as e:
                    raise ValueError(f"{results.name}/{rel}, line {n}: not JSON ({e})") from None
                if not isinstance(rec, dict) or rec.get("condition") not in names:
                    continue
                where = f"{results.name}/{rel}, line {n}"
                h = rec.get("prompt_sha256")
                if not h:
                    if rel.startswith(NO_CHECKSUM):
                        continue
                    raise ValueError(f"{where}: a reply in {rec['condition']} with no prompt checksum")
                if h not in sums.get((rec.get("case_id"), rec["condition"]), ()):
                    raise ValueError(f"{where}: no saved prompt of {rec.get('case_id')} in {rec['condition']} has the "
                                     f"checksum {h}")
                counts[h] += 1
    return counts


def page(counts):
    """SAMPLE_PROMPTS.md: what the check found, then the five prompts of the sample play."""
    path, case_id = SAMPLE
    case = next(c for c in json.loads((STUDY / path).read_text(encoding="utf-8"))["cases"] if c["case_id"] == case_id)
    lines = [
        "# One play's prompts in the five Conditions",
        "",
        "The program `paper_emc2/sample_prompts.py` writes this page from the saved case files and replies.",
        "",
        "Every prompt of Conditions A to E is saved word for word in the case files of "
        "`checkpoint7/nfl-fourth-down/`. They are in the folders `cases_200/`, `cases_between/` and `cases_extra/`. "
        "Each play's `prompts` holds one prompt per "
        "condition, named as in the table of names in the repository's README. The files `cases_reordered.json`, "
        "`cases_rotation2.json` and `cases_rotation3.json` hold the same prompts with the actions in other orders; "
        "for the first 200 plays they are in `position/`. The large models answered the same prompts in Conditions "
        "A and B.",
        "",
        "Each saved reply records the SHA-256 checksum of the prompt it answered. The program checks every reply "
        f"file in `results/`. All {sum(counts.values()):,} saved replies in Conditions A to E carry the checksum of "
        "a saved prompt of their play and condition. The check ties a reply to its play and condition, not to the "
        "order of its actions. It leaves out the judges' runs and the reason-first trial, whose prompts differ by "
        "design. It also skips the replies that record no checksum, none of them in the paper.",
        "",
        f"Below are the five prompts of play `{case_id}` (`{path}`), with the actions in the usual order. Under each "
        "heading are the prompt's checksum and the number of saved replies that answered that exact prompt.",
        "",
    ]
    for paper, cond in CONDITIONS:
        text = case["prompts"][cond]
        h = checksum(text)
        lines += [f"## {paper} (`{cond}`)", "", f"Checksum `{h}`: {counts[h]:,} saved replies.", "",
                  "```text", text, "```", ""]
    return "\n".join(lines)


def main():
    sums = saved_prompts()
    counts = check_replies(sums)
    OUT.write_text(page(counts), encoding="utf-8")
    print(f"wrote {OUT.relative_to(STUDY.parent.parent)}: {sum(counts.values()):,} replies checked")


if __name__ == "__main__":
    main()
