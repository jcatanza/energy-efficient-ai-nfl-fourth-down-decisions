"""Build the paper framework, a Word file the team writes the paper in, from the outline.

The framework gives every section of the paper a heading, its writer, its page budget and its
job, as the preliminary paper outline sets them. Under each heading it copies the outline's
notes for that section in grey, then leaves a placeholder for the draft. It also carries the
draft abstract, the draft bibliography and the outline's "Still to do" list. Every word comes
from the outline file named in SOURCE, so a new outline revision means a new SOURCE and a new
REVISION here, and nothing is typed twice.

The build is byte for byte repeatable: the file's dates are fixed and its zip entries carry one
fixed time, so tests/test_paper_framework.py can check that the committed file equals a fresh
build.

Since 23 November 2026 the team edits the framework on Teams, and this script no longer builds
the current one. Revision 7, paper_framework_11-23-2026-rev07.docx, is the Teams copy, and
revision 6 stays as the record of what the outline built (study log entry 68).

    python paper/build_paper_framework_docx.py
"""

import datetime
import io
import re
import zipfile
from pathlib import Path

import docx
from docx.shared import Pt, RGBColor

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "paper_outline_preliminary_11-22-2026-rev14.md"
REVISION = "11-22-2026-rev06"  # the UTC date, month first, and the revision
OUT = HERE / f"paper_framework_{REVISION}.docx"
DATE_TEXT = "22 November 2026"  # the same UTC date as REVISION, written out
BYLINE = (
    "Joseph Catanzarite, with Claude Sonnet as research partner. "
    f"{DATE_TEXT} (UTC), revision {int(REVISION.rsplit('rev', 1)[1])}."
)
FIXED_TIME = datetime.datetime(2026, 11, 20, 0, 0, 0)
ZIP_TIME = (2026, 11, 20, 0, 0, 0)
GREY = RGBColor(0x59, 0x59, 0x59)
PLACEHOLDER = "[Draft text here]"

# The outline speaks of its own layout; in the framework the abstract and the bibliography
# come later in the file, so these phrases are reworded.
TEXT_FIXES = {
    "Open (a draft is above)": "Open (the outline's draft is below)",
}

INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def working_title(text):
    """The paper's working title, from the outline's "**Working title:**" line."""
    found = re.findall(r"^\*\*Working title:\*\* (.+)$", text, flags=re.MULTILINE)
    if len(found) != 1:
        raise ValueError("the outline needs exactly one line that starts '**Working title:**'")
    title = found[0].strip()
    # The title becomes a plain heading, so Markdown marks would show as typed.
    if re.search(r"[*_`]", title):
        raise ValueError(f"the working title must be plain text: {title}")
    return title


def sections_of(text):
    """The outline's level-2 sections, as {heading: [lines]}."""
    out, current = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return out


def paragraphs(lines):
    """Blank-line separated paragraphs, each joined into one line."""
    out, buf = [], []
    for line in lines + [""]:
        if line.strip():
            buf.append(line.strip())
        elif buf:
            out.append(" ".join(buf))
            buf = []
    return out


def section_rows(lines):
    """The rows of the table of sections: (section, writer, what it holds, pages)."""
    rows = []
    for line in lines:
        if not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Section":
            continue
        if len(cells) != 4:
            raise ValueError(f"a row of the table of sections has {len(cells)} cells: {line}")
        rows.append(tuple(TEXT_FIXES.get(c, c) for c in cells))
    if not rows:
        raise ValueError("the outline has no table of sections")
    cells = {c for line in lines if line.startswith("|") for c in
             (x.strip() for x in line.strip().strip("|").split("|"))}
    stale = set(TEXT_FIXES) - cells
    if stale:
        raise ValueError(f"TEXT_FIXES names cells the outline no longer has: {sorted(stale)}")
    return rows


def plain_name(section):
    """'3. Methodology' -> 'Methodology'."""
    return re.sub(r"^\d+\.\s*", "", section)


def notes_by_section(lines):
    """The numbered items of "What each section rests on": {name: (lead, [bullets])}.

    A line that is neither a new item nor a new bullet, and follows a line of the same item
    with no blank line between, continues that item or bullet. A paragraph after a blank line
    closes the list."""
    notes, name, last, prev_blank = {}, None, None, True
    for line in lines:
        item = re.match(r"^\d+\.\s+\*\*([^*]+)\*\*\s*(.*)$", line)
        if item:
            name = item.group(1).strip()
            # Keep the bold name: the outline's sentence starts with it ("Methodology covers").
            notes[name] = [f"**{name}** {item.group(2).strip()}", []]
            last = "lead"
        elif name and re.match(r"^\s+- ", line):
            notes[name][1].append(line.strip()[2:])
            last = "bullet"
        elif name and line.strip() and not prev_blank:
            if last == "lead":
                notes[name][0] += " " + line.strip()
            else:
                notes[name][1][-1] += " " + line.strip()
        elif name and line.strip() and not line.startswith(" "):
            name = None  # a closing paragraph, not part of an item
        prev_blank = not line.strip()
    return {k: (lead, bullets) for k, (lead, bullets) in notes.items()}


def bibliography(lines):
    """The bibliography's opening note and its subsections: (note, [(heading, [entries])])."""
    note_lines, groups = [], []
    for line in lines:
        if line.startswith("### "):
            groups.append((line[4:].strip(), []))
        elif line.startswith("- ") and groups:
            groups[-1][1].append(line[2:].strip())
        elif line.strip() and groups and groups[-1][1]:
            groups[-1][1][-1] += " " + line.strip()  # a wrapped entry
        elif not groups:
            note_lines.append(line)
    return " ".join(paragraphs(note_lines)), groups


def numbered(lines):
    return [re.sub(r"^\d+\.\s+", "", ln).strip() for ln in lines if re.match(r"^\d+\.\s", ln)]


def add_runs(par, text, grey=False):
    """Add text to a paragraph, turning **bold**, *italic*, `code` and links into runs."""
    for part in INLINE.split(text):
        if not part:
            continue
        bold = italic = False
        if part.startswith("**") and part.endswith("**"):
            part, bold = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part = part[1:-1]
        elif part.startswith("[") and "](" in part:
            part = part[1 : part.index("](")]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, italic = part[1:-1], True
        run = par.add_run(part)
        run.bold, run.italic = bold or None, italic or None
        if grey:
            run.font.color.rgb = GREY
    return par


def add_placeholder(doc):
    run = doc.add_paragraph().add_run(PLACEHOLDER)
    run.italic = True
    run.font.color.rgb = GREY


def add_notes(doc, lead, bullets):
    doc.add_paragraph().add_run("Notes from the outline:").bold = True
    if lead:
        add_runs(doc.add_paragraph(), lead, grey=True)
    for b in bullets:
        add_runs(doc.add_paragraph(style="List Bullet"), b, grey=True)


def build_document(text):
    parts = sections_of(text)
    for needed in ("Draft abstract", "The sections", "What each section rests on",
                   "Bibliography (draft)", "Still to do"):
        if needed not in parts:
            raise ValueError(f"the outline has no section '{needed}'")
    rows = section_rows(parts["The sections"])
    notes = notes_by_section(parts["What each section rests on"])
    unknown = set(notes) - {plain_name(r[0]) for r in rows}
    if unknown:
        raise ValueError(f"notes for sections the table does not name: {sorted(unknown)}")
    abstract = paragraphs(parts["Draft abstract"])
    bib_note, bib = bibliography(parts["Bibliography (draft)"])

    doc = docx.Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    props = doc.core_properties
    props.title = "NFL fourth-down study: paper framework"
    props.author = props.last_modified_by = "Joseph Catanzarite"
    props.created = props.modified = FIXED_TIME
    props.revision = int(REVISION.rsplit("rev", 1)[1])

    doc.add_heading(working_title(text), level=0)
    outline_rev = int(re.search(r"rev(\d+)", SOURCE.name).group(1))
    doc.add_paragraph(
        "This framework for the NFL fourth-down paper is built from the preliminary paper "
        f"outline, revision {outline_rev}."
    )
    doc.add_paragraph(BYLINE)
    doc.add_paragraph().add_run("Authors and their order: [to be agreed]").italic = True

    doc.add_heading("How to use this framework", level=1)
    for line in (
        "Each section below gives its writer, its page budget and its job, as the outline sets "
        "them.",
        "Grey text holds the outline's notes for the section. Replace it with the section's "
        "prose.",
        f"Write the draft where \"{PLACEHOLDER}\" stands.",
        "The page budgets follow AAAI-27's format, which the EMC2-12 workshop uses: 7 pages of "
        "content, and up to 2 more pages for references only. Ian confirms the venue on 25 "
        "November.",
    ):
        doc.add_paragraph(line, style="List Bullet")

    for section, writer, holds, pages in rows:
        name = plain_name(section)
        doc.add_heading(section, level=1)
        meta = doc.add_paragraph()
        meta.add_run("Writer: ").bold = True
        add_runs(meta, writer)
        meta.add_run("   Pages: ").bold = True
        add_runs(meta, pages)
        held = doc.add_paragraph()
        held.add_run("What it holds: ").bold = True
        add_runs(held, holds)
        if name == "Abstract":
            doc.add_paragraph().add_run("The outline's draft abstract:").bold = True
            for p in abstract:
                add_runs(doc.add_paragraph(), p, grey=True)
        if name in notes:
            add_notes(doc, *notes[name])
        if name == "References":
            add_runs(doc.add_paragraph(), bib_note, grey=True)
            for heading, entries in bib:
                doc.add_heading(heading, level=2)
                for e in entries:
                    add_runs(doc.add_paragraph(style="List Bullet"), e, grey=True)
        else:
            add_placeholder(doc)

    doc.add_heading("Still to do, from the outline", level=1)
    for item in numbered(parts["Still to do"]):
        add_runs(doc.add_paragraph(style="List Number"), item)
    return doc


def fixed_zip(raw):
    """The same zip with one fixed time on every entry, so two builds give the same bytes."""
    src = zipfile.ZipFile(io.BytesIO(raw))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            fixed = zipfile.ZipInfo(info.filename, date_time=ZIP_TIME)
            fixed.compress_type = zipfile.ZIP_DEFLATED
            fixed.external_attr = 0o644 << 16
            dst.writestr(fixed, src.read(info.filename))
    return out.getvalue()


def build():
    buf = io.BytesIO()
    build_document(SOURCE.read_text(encoding="utf-8")).save(buf)
    return fixed_zip(buf.getvalue())


def main():
    OUT.write_bytes(build())
    print(f"wrote {OUT.relative_to(HERE.parent.parent.parent)}")


if __name__ == "__main__":
    main()
