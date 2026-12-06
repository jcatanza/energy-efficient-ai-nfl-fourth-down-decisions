"""The reliability rows of results/equal_weights_scores_449.csv, as the EMC2 paper's programs read them.

equal_weights/score_equal_weights.py --plays 449 writes the CSV: one row per model+condition, every play counting the
same (study log entry 81). This module gives those rows back with the model's id and the condition's name in the
replies, in the scorer's order, so that a program need not rerun the 100,000 redraws.
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "equal_weights"))

import score_equal_weights as ew  # noqa: E402

SCORES = STUDY / "results" / "equal_weights_scores_449.csv"


def reliability_rows(path=SCORES):
    """[{model, cond, point, lo, hi, passes}] for the 54 model+conditions, in the CSV's order."""
    model_of = {name: model for model, name in ew.sc.NAMES.items()}
    cond_of = {label: cond for cond, label in ew.SMALL_CONDITIONS + ew.LARGE_BASELINES}
    rows = []
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["section"] != "reliability":
                continue
            rows.append(
                dict(
                    model=model_of[r["model"]],
                    cond=cond_of[r["condition"]],
                    point=float(r["figure_pp"]),
                    lo=float(r["ci95_low_pp"]),
                    hi=float(r["ci95_high_pp"]),
                    passes=r["passes"] == "True",
                )
            )
    if len(rows) != 54:
        raise ValueError(f"{path.name} holds {len(rows)} reliability rows, not 54")
    return rows
