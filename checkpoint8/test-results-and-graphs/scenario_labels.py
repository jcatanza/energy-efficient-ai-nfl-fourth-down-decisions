"""Checkpoint8 reporting labels. Checkpoint7 condition codes and files stay unchanged."""

LEGACY_TO_NEW = {
    "B": "A", "C": "B", "G": "C", "B+H": "D", "C+H": "E", "D": "F",
    "E": "Large Models Baseline 1", "F": "Large Models Baseline 2",
}
NEW_TO_LEGACY = {new: old for old, new in LEGACY_TO_NEW.items()}
LABELS = {
    "A": "Test A — Game status",
    "B": "Test B — Game status + success probabilities",
    "C": "Test C — Game status + success probabilities + expected points and risk assessments",
    "D": "Test D — Game status + six rules",
    "E": "Test E — Game status + success probabilities + six rules",
    "F": "Small Models Baseline",
    "Large Models Baseline 1": "Large Models Baseline 1",
    "Large Models Baseline 2": "Large Models Baseline 2",
}
SMALL_TESTS = ("A", "B", "C", "D", "E")
SMALL_BASELINE = "F"
LARGE_BASELINES = ("Large Models Baseline 1", "Large Models Baseline 2")
COMPARISONS = {"C-B": "B-A", "G-B": "C-A", "G-C": "C-B"}


def rename_difference_column(column):
    if column in COMPARISONS:
        return COMPARISONS[column]
    for old, new in (("B", "A"), ("C", "B"), ("G", "C")):
        if column.startswith(old + "_"):
            return new + column[len(old):]
    return column
