"""System G's inputs and prompts, from Lu Zhu's risk-assessment code in checkpoint8/risk_assessment.

System G gives a small model system C's prompt plus three things from Lu's code (commit 63a3b3d,
14 November 2026): each action's expected points, the need to take risk and the capacity to
absorb risk. Joseph Catanzarite agreed on 16 November 2026 to run it on all 300 plays, in every
order, as a fourth condition named "risk". The 149 extra plays of cases_extra/ (study log
entry 78) get the same prompts.

1. Expected points. Lu's case CSV holds them for the 200 test plays
   (checkpoint8/risk_assessment/nfl_fourth_down_cases.csv). For the 100 between plays this
   script runs her calculation on cases_between/ and writes system_g/between_cases_with_ep.csv,
   and on cases_extra/, writing system_g/extra_cases_with_ep.csv.
   That step needs her pinned packages (action_risk/requirements-ep-prototype.txt):

       uvx --with-requirements ../../checkpoint8/risk_assessment/action_risk/requirements-ep-prototype.txt \
           python system_g/build_g_inputs.py --rebuild-between

   The extra plays take --rebuild-extra instead.

2. The risk assessment. Lu's make_case (build_json_cases.py) turns each CSV row into her
   risk_assessment block: expected points rounded to two decimals, and the two labels with her
   reasons, from rules version score_clock_capacity_v1. For the 200 test plays the script checks
   that every block equals the one in her committed test_cases.json. It writes all 449 blocks to
   system_g/g_inputs.json.

3. The prompts. In every case file, the "risk" prompt is that file's system C prompt with G's
   lines added after the success chances. The expected-points lines follow the order of the
   actions in that file, so the order files stay balanced. Rerun this script after
   cases/build_cases.py or position/make_reordered.py, because it rebuilds every "risk" prompt,
   and every "risk_no_labels" prompt of part 4, from the file's current system C prompt.

       python system_g/build_g_inputs.py      # standard library only

4. G without the labels. Joseph Catanzarite asked on 25 November 2026 to split G's change from
   system C into the part from the expected points and the part from the two labels. The
   "risk_no_labels" prompt is the "risk" prompt with the risk-assessment lines left out: system
   C's prompt plus the expected points and their definition. The script writes both prompts.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = STUDY.parent.parent
RISK = REPO / "checkpoint8" / "risk_assessment"
sys.path.insert(0, str(RISK))
sys.path.insert(0, str(RISK / "game_status_risk"))

import build_json_cases as lu  # noqa: E402

CONDITION = "risk"
NO_LABELS = "risk_no_labels"  # G's prompt without the two risk labels (part 4 above)
LU_CSV_200 = RISK / "nfl_fourth_down_cases.csv"
LU_JSON_200 = RISK / "test_cases.json"
BETWEEN_CSV = HERE / "between_cases_with_ep.csv"
EXTRA_CSV = HERE / "extra_cases_with_ep.csv"
G_INPUTS = HERE / "g_inputs.json"
CASE_FILES = (
    STUDY / "cases_200" / "cases.json",
    STUDY / "position" / "cases_reordered.json",
    STUDY / "position" / "cases_rotation2.json",
    STUDY / "position" / "cases_rotation3.json",
    STUDY / "cases_between" / "cases.json",
    STUDY / "cases_between" / "cases_reordered.json",
    STUDY / "cases_between" / "cases_rotation2.json",
    STUDY / "cases_between" / "cases_rotation3.json",
    STUDY / "cases_extra" / "cases.json",
    STUDY / "cases_extra" / "cases_reordered.json",
    STUDY / "cases_extra" / "cases_rotation2.json",
    STUDY / "cases_extra" / "cases_rotation3.json",
)
AFTER = {
    "try_for_first_down": "a try for a first down",
    "field_goal": "a field goal",
    "punt": "a punt",
}
ESTIMATES = "\nEstimates from a statistical model:\n"
REPLY = "\n\nReply with JSON only"


def rebuild(folder, out, expected):
    """Lu's expected-points calculation on one folder of cases."""
    sys.path.insert(0, str(RISK / "action_risk"))
    import build_nfl_cases as ep_cases

    ep_cases.main(
        key=STUDY / folder / "key.json",
        cases_file=STUDY / folder / "cases.json",
        out=out,
        expected=expected,
    )
    # Her metadata maps each source path to its SHA-256. The secret scan reads a hash beside
    # ".../key.json" as a credential, so the sources become a list of path and hash pairs.
    meta_path = out.with_suffix(".meta.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["sources"] = [{"path": k, "sha256": v} for k, v in meta["sources"].items()]
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


def blocks_from(csv_path):
    with csv_path.open(newline="", encoding="utf-8") as handle:
        return {
            case["case_id"]: case["risk_assessment"]
            for case in map(lu.make_case, csv.DictReader(handle))
        }


def g_inputs():
    """Lu's risk_assessment block for each of the 449 plays; her 200 checked against her JSON."""
    test = blocks_from(LU_CSV_200)
    committed = {
        c["case_id"]: c["risk_assessment"]
        for c in json.loads(LU_JSON_200.read_text(encoding="utf-8"))["cases"]
    }
    if test != committed:
        bad = sorted(c for c in committed if test.get(c) != committed[c])
        raise ValueError(f"blocks differ from Lu's test_cases.json: {bad[:5]}")
    between, extra = blocks_from(BETWEEN_CSV), blocks_from(EXTRA_CSV)
    blocks = {**test, **between, **extra}
    if (len(test), len(between), len(extra), len(blocks)) != (200, 100, 149, 449):
        raise ValueError(
            "expected 200 test plays, 100 between plays and 149 extra plays"
        )
    return blocks


def points_lines(actions, block):
    """The expected-points lines and their definition, in the order of the play's actions.

    Both G prompts carry these lines; the "risk" prompt adds the two labels after them.
    """
    points = block["expected_points_by_action"]
    if set(points) != set(actions):
        raise ValueError(
            f"expected points for {sorted(points)}, actions {sorted(actions)}"
        )
    lines = [f"- Expected points after {AFTER[a]}: {points[a]:.2f}" for a in actions]
    return (
        "\n".join(lines)
        + f"\n\nExpected points definition: {block['expected_points_definition']}"
    )


def g_lines(actions, block):
    """The lines G adds to system C's prompt, in the order of the play's actions."""
    need, capacity = block["need_to_take_risk"], block["capacity_to_absorb_risk"]
    return (
        points_lines(actions, block)
        + "\n\nRisk assessment from fixed rules:"
        + f"\n- Need to take risk: {need['level']}. {need['reason']}"
        + f"\n- Capacity to absorb risk: {capacity['level']}. {capacity['reason']}"
    )


def with_lines(case, lines):
    """System C's prompt with the given lines added after the success chances."""
    prompt = case["prompts"]["components"]
    if prompt.count(ESTIMATES) != 1 or prompt.count(REPLY) != 1:
        raise ValueError(f"{case['case_id']}: unexpected system C prompt")
    if prompt.index(ESTIMATES) > prompt.index(REPLY):
        raise ValueError(f"{case['case_id']}: estimates after the reply format")
    head, tail = prompt.split(REPLY)
    return f"{head}\n{lines}{REPLY}{tail}"


def risk_prompt(case, block):
    """System C's prompt with G's lines added after the success chances."""
    return with_lines(case, g_lines(case["actions"], block))


def no_labels_prompt(case, block):
    """System C's prompt with the expected points alone: G's prompt without the two labels."""
    return with_lines(case, points_lines(case["actions"], block))


def add_prompts(blocks, files=CASE_FILES):
    """Write both G prompts into every case file; returns the number of plays written."""
    written = 0
    for path in files:
        document = json.loads(path.read_text(encoding="utf-8"))
        for case in document["cases"]:
            block = blocks[case["case_id"]]
            case["prompts"][CONDITION] = risk_prompt(case, block)
            case["prompts"][NO_LABELS] = no_labels_prompt(case, block)
            written += 1
        path.write_text(
            json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--rebuild-between",
        action="store_true",
        help="first rerun Lu's expected-points calculation on the 100 between plays",
    )
    ap.add_argument(
        "--rebuild-extra",
        action="store_true",
        help="first rerun Lu's expected-points calculation on the 149 extra plays",
    )
    args = ap.parse_args(argv)
    if args.rebuild_between:
        rebuild("cases_between", BETWEEN_CSV, 100)
    if args.rebuild_extra:
        rebuild("cases_extra", EXTRA_CSV, 149)
    blocks = g_inputs()
    G_INPUTS.write_text(
        json.dumps(
            {
                "source": "checkpoint8/risk_assessment, Lu Zhu, commit 63a3b3d",
                "rule_version": "score_clock_capacity_v1",
                "cases": blocks,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    n = add_prompts(blocks)
    print(
        f"wrote {G_INPUTS.relative_to(STUDY)} ({len(blocks)} plays) and, for {n} cases,"
        f" a {CONDITION} and a {NO_LABELS} prompt"
    )


if __name__ == "__main__":
    main()
