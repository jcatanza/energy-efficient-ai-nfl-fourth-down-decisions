"""Write each Markdown table of a results page as its own CSV file.

Lu Zhu asked on 14 November 2026 for every generated table as a CSV file, named after the
script that makes it, so that each table of the paper can be traced to its script. Joseph
Catanzarite agreed the names and columns below the same day (study log entry 39).

Names. A CSV's name is the script's name, then the table's heading, in lowercase words
joined by underscores. "## Table 1. Language models" on the page that
exec_summary/build_at_a_glance.py writes becomes
results/tables/build_at_a_glance_language_models.csv. A leading "Table N." is left out.
When one heading holds several tables, each gets a number: ..._1, ..._2.

Columns. The CSV comes from the Markdown table itself, so the two cannot disagree, and it
keeps the figures as the page shows them. A cell that packs several facts is split. In
"**0.58 (0.32 to 0.92)**", 0.58 is the figure, 0.32 to 0.92 its 95% range, and the bold
marks it reliable (its whole 95% range lies under 1 point), which is what bold means on
every page that uses it. Such a column becomes four: "(figure)", "(range low)",
"(range high)" and "(reliable)", which says yes or no. A column is split when any of its
cells has a 95% range or bold, or its heading says "percentage points lost". Range columns
appear only where a cell has a range, and the reliable column only in a table that uses
bold. A figure in italics, "_0.22 (0.13 to 0.32)_", is a benchmark's: the paper states no
verdict for it, so its reliable column says "-" (study log entry 64). Every other cell keeps its
text, without the Markdown marks.

Each registered script calls write() right after it writes its page. Run this file to
write the CSVs of every registered page from the pages as they stand:

    python -I checkpoint7/nfl-fourth-down/table_csvs.py
"""

import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parent
RESULTS = STUDY / "results"
TABLES = RESULTS / "tables"

# page in results/ -> the script that writes it, relative to the study folder.
PAGES = {
    "at_a_glance.md": "exec_summary/build_at_a_glance.py",
    "scores_200.md": "scores_200/score_200.py",
    "nimble_scores.md": "colab/score_nimble.py",
    "rules_2026_score.md": "rules_page/score_rules_2026.py",
    "gemma4_colab_scores.md": "colab/score_gemma4_colab.py",
    "real_mix_scores.md": "real_mix/score_real_mix.py",
    "tev1_scores.md": "colab/score_tev1.py",
    "trees_table4.md": "ml_baseline/score_trees_table4.py",
    "invalid_as_worst.md": "real_mix/invalid_as_worst.py",
}

# One script, one page: the CSV names and the clean-up of old files rely on it.
if len({Path(script).stem for script in PAGES.values()}) != len(PAGES):
    raise ValueError("two registered pages come from scripts with the same name")

NUMBER = r"[+\-−]?\d+(?:\.\d+)?"
FIGURE = re.compile(rf"^({NUMBER})(?: \(({NUMBER}) to ({NUMBER})\))?$")
RANGE = re.compile(rf"\({NUMBER} to {NUMBER}\)")
POINTS_LOST = "percentage points lost"
PARTS = ("figure", "range low", "range high", "reliable")


def cells(line):
    """The cells of one Markdown table line, stripped."""
    inner = line.strip()
    if not (inner.startswith("|") and inner.endswith("|")):
        raise ValueError(f"not a table line: {line!r}")
    if "\\|" in inner:
        raise ValueError(f"escaped pipe in a table line: {line!r}")
    return [c.strip() for c in inner[1:-1].split("|")]


def plain(cell):
    """A cell's text without Markdown bold and code marks."""
    return cell.replace("**", "").replace("`", "").strip()


def slug(heading):
    text = re.sub(r"^#+\s*", "", heading)
    text = re.sub(r"^Table \d+\.\s*", "", text)
    name = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    if not name:
        raise ValueError(f"heading gives no name: {heading!r}")
    return name


def table_headings(text):
    """[(name, heading text)] for every Markdown table of a page, in page order: the name that
    page_tables gives it, and the text of the heading above it, without its # marks."""
    names = [name for name, _, _ in page_tables(text)]
    headings = [heading.lstrip("#").strip() for heading, _, _ in table_blocks(text)]
    return list(zip(names, headings))


def page_tables(text):
    """[(name, header, rows)] for every Markdown table of a page, in page order."""
    found = table_blocks(text)
    per_heading, seen, out = Counter(h for h, _, _ in found), Counter(), []
    for heading, header, rows in found:
        name = slug(heading)
        if per_heading[heading] > 1:
            seen[heading] += 1
            name = f"{name}_{seen[heading]}"
        out.append((name, header, rows))
    names = [name for name, _, _ in out]
    if len(set(names)) != len(names):
        raise ValueError(
            f"two tables share a name: {sorted(n for n in names if names.count(n) > 1)}"
        )
    return out


def table_blocks(text):
    """[(heading line, header, rows)] for every Markdown table of a page, in page order."""
    lines = text.splitlines()
    found, heading, i = [], None, 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("#"):
            heading = line
        elif (
            line.startswith("|")
            and i + 1 < len(lines)
            and lines[i + 1].startswith("|---")
        ):
            if heading is None:
                raise ValueError("a table comes before any heading")
            header, rows = cells(line), []
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                row = cells(lines[i])
                if len(row) != len(header):
                    raise ValueError(
                        f"{heading}: a row has {len(row)} cells, not {len(header)}"
                    )
                rows.append(row)
                i += 1
            found.append((heading, header, rows))
            continue
        i += 1
    return found


def column_parts(title, column, bold_table):
    """Which of figure, range low, range high and reliable a column splits into; () keeps it."""
    has_range = any(RANGE.search(c) for c in column)
    has_bold = any("**" in c for c in column)
    if not (has_range or has_bold or POINTS_LOST in title.lower()):
        return ()
    parts = ["figure"]
    if has_range:
        parts += ["range low", "range high"]
    if bold_table:
        parts.append("reliable")
    # A figure with nothing beside it needs no split.
    return tuple(parts) if len(parts) > 1 else ()


def split_cell(cell, parts):
    text = plain(cell)
    # An italic figure is a benchmark's, shown for reference with no test.
    reference = (
        len(text) > 2 and text.startswith("_") and text.endswith("_")
        and FIGURE.match(text[1:-1]) is not None
    )
    if reference:
        text = text[1:-1]
    match = FIGURE.match(text)
    if not match:
        return [text] + [""] * (len(parts) - 1)
    figure, low, high = (
        v.replace("−", "-") if v else v for v in match.groups()
    )  # a typographic minus would not read as a number
    values = {
        "figure": figure,
        "range low": low or "",
        "range high": high or "",
        "reliable": "-" if reference else "yes" if cell.strip().startswith("**") else "no",
    }
    return [values[p] for p in parts]


def table_rows(header, rows):
    """The CSV rows of one Markdown table: a header row, then one row per table row."""
    bold_table = any("**" in c for row in rows for c in row)
    plans = [
        column_parts(title, [row[j] for row in rows], bold_table)
        for j, title in enumerate(header)
    ]
    base = [re.sub(r"\s*\(95% range\)$", "", plain(t)) for t in header]
    out_header = []
    for title, parts in zip(base, plans):
        out_header += [f"{title} ({p})" for p in parts] if parts else [title]
    out = [out_header]
    for row in rows:
        line = []
        for cell, parts in zip(row, plans):
            line += split_cell(cell, parts) if parts else [plain(cell)]
        out.append(line)
    return out


def csv_text(rows):
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(rows)
    return buffer.getvalue()


def page_csvs(page_name, text):
    """{csv file name: its text} for one registered page."""
    script = Path(PAGES[page_name]).stem
    return {
        f"{script}_{name}.csv": csv_text(table_rows(header, rows))
        for name, header, rows in page_tables(text)
    }


def write(page_path, script_path):
    """Write the CSVs of a page its own script has just written, and remove stale ones."""
    page_path, script_path = Path(page_path).resolve(), Path(script_path).resolve()
    page_name = page_path.name
    if page_path.parent != RESULTS or page_name not in PAGES:
        raise ValueError(f"{page_path} is not a registered results page")
    if script_path != (STUDY / PAGES[page_name]).resolve():
        raise ValueError(
            f"{page_name} is registered to {PAGES[page_name]}, not {script_path}"
        )
    files = page_csvs(page_name, page_path.read_text(encoding="utf-8"))
    TABLES.mkdir(exist_ok=True)
    prefix = Path(PAGES[page_name]).stem + "_"
    for old in TABLES.glob(prefix + "*.csv"):
        if old.name not in files and owner(old.name) == page_name:
            old.unlink()
    for name, text in files.items():
        (TABLES / name).write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} CSV files for {page_name} in {TABLES}")
    return sorted(files)


def owner(csv_name):
    """The registered page whose script name is the longest prefix of a CSV's name."""
    matches = [
        page
        for page, script in PAGES.items()
        if csv_name.startswith(Path(script).stem + "_")
    ]
    return max(matches, key=lambda page: len(Path(PAGES[page]).stem), default=None)


def main():
    for page_name, script in PAGES.items():
        write(RESULTS / page_name, STUDY / script)


if __name__ == "__main__":
    sys.exit(main())
