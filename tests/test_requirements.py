"""
Every package that tests/requirements.txt lists must be installed.

A test that needs a missing package skips itself. On 14 November 2026 a run without nbformat
and markdown looked clean while 39 tests never ran. This test fails instead, and names each
missing package. Install them all with:
    pip install -r tests/requirements.txt
"""

import re
import unittest
from importlib import metadata
from pathlib import Path

REQUIREMENTS = Path(__file__).resolve().parent / "requirements.txt"


def packages(text):
    """The package names of a requirements file, without comments, extras or version pins."""
    names = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            names.append(re.split(r"[\s\[<>=!~;]", line, maxsplit=1)[0])
    return names


def installed(name):
    try:
        metadata.version(name)
    except metadata.PackageNotFoundError:
        return False
    return True


class RequirementsTest(unittest.TestCase):
    def test_every_listed_package_is_installed(self):
        listed = packages(REQUIREMENTS.read_text(encoding="utf-8"))
        self.assertIn("nbformat", listed)
        missing = [name for name in listed if not installed(name)]
        self.assertEqual(
            missing,
            [],
            f"not installed: {', '.join(missing)}; run pip install -r tests/requirements.txt",
        )

    def test_names_come_without_comments_extras_or_pins(self):
        text = "# a note\nnumpy>=1.26\nmarkdown  # for the pages\nrequests[socks]\n\n"
        self.assertEqual(packages(text), ["numpy", "markdown", "requests"])

    def test_a_package_that_is_not_installed_is_reported(self):
        self.assertFalse(installed("no-such-package-for-thea-tests"))


if __name__ == "__main__":
    unittest.main()
