"""Checkpoint8 reporting labels. Checkpoint7 condition codes and files stay unchanged."""

LEGACY_TO_NEW = {
    "B": "A", "C": "B", "G without labels": "C", "B+H": "D", "C+H": "E", "D": "F",
    "E": "Large Models Baseline 1", "F": "Large Models Baseline 2",
}
NEW_TO_LEGACY = {new: old for old, new in LEGACY_TO_NEW.items()}
LABELS = {
    "A": "Test A — Game status",
    "B": "Test B — Game status + success probabilities",
    "C": "Test C — Game status + success probabilities + expected points",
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


def results_folder(here, plays):
    """Where a program reads and writes: this folder for the 300 plays, plays_449/ for all 449
    (study log entry 80), so the 300-play files stay as they are."""
    if plays not in (300, 449):
        raise ValueError(f"plays is 300 or 449, not {plays}")
    if plays == 300:
        return here
    folder = here / "plays_449"
    folder.mkdir(exist_ok=True)
    return folder


def add_plays_option(parser):
    parser.add_argument("--plays", type=int, choices=(300, 449), default=300,
                        help="the 300 earlier plays, or all 449 (files in plays_449/)")
    return parser
