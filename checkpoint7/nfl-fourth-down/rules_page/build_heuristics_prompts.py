"""The prompts of the two heuristics trials: system B's or system C's prompt plus System H's heuristics.

Joseph Catanzarite approved the trials on 17 November 2026 (study log entry 54):

- "B plus the heuristics", condition "heuristics_b": system B's prompt (condition "none") with the
  heuristics page added before the reply format. The model then has what System H has: the game
  situation and the six heuristics.
- "C plus the heuristics", condition "heuristics_c": system C's prompt (condition "components")
  with the same page added after the success chances, before the reply format.

The page is the frozen text of rules_page/rules_page.txt, word for word; tests/test_nfl_rules_page.py
pins its SHA-256. Its own text says "rules of thumb" and "rule 6", and it stays as approved.

Every case file gets both prompts, so the order files stay balanced: each prompt keeps its
file's order of the actions. Rerun this script after cases/build_cases.py or
position/make_reordered.py, because it rebuilds both prompts from each file's current B and C
prompts.

    python rules_page/build_heuristics_prompts.py      # standard library only
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
PAGE = HERE / "rules_page.txt"
# condition written -> the condition whose prompt it extends
CONDITIONS = {"heuristics_b": "none", "heuristics_c": "components"}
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
REPLY = "\n\nReply with JSON only"


def page_text(path=PAGE):
    """The heuristics page as a model reads it: its text with Unix line endings, no end newline."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n")


def with_heuristics(prompt, page, case_id="?"):
    """The prompt with the heuristics page added as its own block, just before the reply format."""
    if prompt.count(REPLY) != 1:
        raise ValueError(
            f"{case_id}: the prompt must hold the reply format exactly once"
        )
    if page in prompt:
        raise ValueError(f"{case_id}: the prompt already holds the heuristics page")
    head, tail = prompt.split(REPLY)
    return f"{head}\n\n{page}{REPLY}{tail}"


def add_prompts(files=CASE_FILES, page=None):
    """Write both heuristics prompts into every case file; returns the number of prompts written."""
    page = page_text() if page is None else page
    written = 0
    for path in files:
        document = json.loads(path.read_text(encoding="utf-8"))
        for case in document["cases"]:
            prompts = case["prompts"]
            for cond, base in CONDITIONS.items():
                prompts[cond] = with_heuristics(prompts[base], page, case["case_id"])
                written += 1
        path.write_text(
            json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return written


def main():
    n = add_prompts()
    print(f"wrote {n} heuristics prompts into {len(CASE_FILES)} case files")


if __name__ == "__main__":
    main()
