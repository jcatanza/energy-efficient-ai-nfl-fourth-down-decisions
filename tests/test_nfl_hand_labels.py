"""Every hand-labeled set names who labeled it.

checkpoint7/nfl-fourth-down/hand_labels.json lists each file of hand labels with its labeler.
These tests fail when a file holds filled hand labels but is missing from that list, so a new
set cannot be committed without saying who labeled it.
"""

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
REGISTRY = STUDY / "hand_labels.json"


def label_columns(header):
    """Columns that hold hand labels: any whose name says label, except the row's label_id."""
    return [
        c
        for c in header
        if "label" in c.lower() and c.strip().lstrip("\ufeff").lower() != "label_id"
    ]


def has_filled_labels(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        cols = label_columns(reader.fieldnames or [])
        if not cols:
            return False
        return any((row.get(c) or "").strip() for row in reader for c in cols)


def registry():
    return {
        s["file"]: s for s in json.loads(REGISTRY.read_text(encoding="utf-8"))["sets"]
    }


class TestHandLabels(unittest.TestCase):
    def test_every_filled_label_file_names_its_labeler(self):
        listed = registry()
        for path in sorted(STUDY.rglob("*.csv")):
            if not has_filled_labels(path):
                continue
            rel = path.relative_to(STUDY).as_posix()
            with self.subTest(file=rel):
                self.assertIn(
                    rel, listed, f"{rel} holds hand labels; add it to hand_labels.json"
                )
                self.assertTrue(listed[rel]["labeler"].strip())

    def test_every_listed_set_exists_and_is_labeled(self):
        for rel, entry in registry().items():
            with self.subTest(file=rel):
                self.assertTrue((STUDY / rel).exists())
                self.assertTrue(has_filled_labels(STUDY / rel))
                self.assertTrue(entry["labeler"].strip())

    def test_the_second_sheet_labels_name_their_labeler(self):
        rel = "judge/labels_sheet_2_second.csv"
        self.assertTrue(has_filled_labels(STUDY / rel))
        self.assertEqual(registry()[rel]["labeler"], "Louis Pierre")

    def test_the_label_id_column_is_not_a_label(self):
        self.assertEqual(label_columns(["﻿label_id", "your_label"]), ["your_label"])


if __name__ == "__main__":
    unittest.main()
