"""Keep the lines a program prints and write them, unchanged, as a results page.

The EMC2 paper's checks print their results. A Page prints each line as before and also keeps it; write() puts the
kept lines under a title and a short note, in a text block, in results/.
"""

from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"


class Page:
    def __init__(self, title, about):
        self.title, self.about, self.lines = title, about, []

    def say(self, text=""):
        """Print text as print() would, and keep it for the page."""
        text = str(text)
        print(text)
        self.lines.extend(text.split("\n"))

    def text(self):
        return "\n".join([f"# {self.title}", "", self.about, "", "```text", *self.lines, "```", ""])

    def write(self, name, folder=RESULTS):
        path = Path(folder) / name
        path.write_text(self.text(), encoding="utf-8")
        print("wrote", path)
        return path
