"""
Offline tests of the links between Markdown files, and of the paper folder's README.

Old records keep links that no longer work: results-index revisions 1 to 8 point to figures of Lu Zhu's that the
repository no longer holds, and Lu Zhu's efficiency page links to a file that is not in the repository (study log
entry 87). Every other link must work.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "checkpoint7" / "nfl-fourth-down" / "paper"
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
# The records whose broken links stay, as they were written (study log entry 87).
RECORDS = {f"checkpoint7/nfl-fourth-down/paper/results-tables-documents-and-figures-index_{d}-rev{r:02d}.md"
           for d, r in [("11-19-2026", 1), ("11-20-2026", 2), ("11-20-2026", 3), ("11-20-2026", 4),
                        ("11-22-2026", 5), ("11-22-2026", 6), ("11-22-2026", 7), ("11-22-2026", 8)]}
RECORDS.add("checkpoint8/test-results-and-graphs/computational_effeciency_analysis/computational_effeciency_analysis.md")


def broken_links():
    """(file, target) for each link to a file that is not there, over the Markdown files git tracks.

    Without git, it reads every Markdown file outside hidden folders.
    """
    try:
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "*.md"], capture_output=True, check=True)
        paths = [ROOT / p for p in listed.stdout.decode("utf-8").split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        paths = [p for p in ROOT.rglob("*.md") if not any(s.startswith(".") for s in p.relative_to(ROOT).parts)]
    out = []
    for path in sorted(paths):
        rel = path.relative_to(ROOT)
        for m in LINK.finditer(path.read_text(encoding="utf-8")):
            target = m.group(1).split("#")[0]
            if target and not re.match(r"[a-z]+:", target) and not (path.parent / target).exists():
                out.append((rel.as_posix(), m.group(1)))
    return out


class TestMarkdownLinks(unittest.TestCase):
    def test_every_link_works_outside_the_records(self):
        broken = broken_links()
        self.assertEqual([b for b in broken if b[0] not in RECORDS], [])
        self.assertLessEqual(len(broken), 37)

    def test_a_missing_target_is_found(self):
        self.assertTrue(any(t.endswith("model_performance_BCDG.png") for _, t in broken_links()))


class TestPaperReadme(unittest.TestCase):
    def test_it_names_the_newest_index(self):
        builder = (PAPER / "build_results_index.py").read_text(encoding="utf-8")
        revision = re.search(r'^REVISION = "([^"]+)"', builder, flags=re.M).group(1)
        text = (PAPER / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"[`results-tables-documents-and-figures-index_{revision}.md`]", text)
        self.assertIn(f"revision {int(revision.rsplit('rev', 1)[1])} of", text)

    def test_it_names_every_file_of_the_folder(self):
        text = (PAPER / "README.md").read_text(encoding="utf-8")
        for path in PAPER.iterdir():
            if not path.is_file() or path.name == "README.md" or path.name.startswith("."):
                continue
            stem = re.sub(r"_\d{2}-\d{2}-\d{4}-rev\d+\.\w+$", "", path.name)
            self.assertTrue(path.name in text or f"`{stem}_*" in text, path.name)


if __name__ == "__main__":
    unittest.main()
