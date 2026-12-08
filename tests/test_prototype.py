"""Static checks on the prototype skill (phase 06 task 13: R16.1, R16.2, R16.3; D27, D28, D32, D33).

The fixture-run half of R16.2 and R16.3 is tests/check-prototype.py.

Run: python3 -m unittest tests/test_prototype.py
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "skills", "prototype")
FILES = ["SKILL.md", "LOGIC.md", "UI.md"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def notice():
    readme = read(os.path.join(ROOT, "README.md"))
    m = re.search(r"^## NOTICE\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    return m.group(1) if m else ""


class Origin(unittest.TestCase):
    """R16.1: SKILL names its origin, README NOTICE lists it, no "issue" wording left."""

    def test_all_three_files_exist(self):
        for name in FILES:
            with self.subTest(file=name):
                self.assertTrue(os.path.isfile(os.path.join(DIR, name)))

    def test_skill_names_its_origin(self):
        self.assertRegex(read(os.path.join(DIR, "SKILL.md")),
                         r"(?m)^_Adapted from Matt Pocock's `prototype` skill "
                         r"\(MIT; see README § NOTICE and LICENSE\)\. ")

    def test_notice_lists_prototype(self):
        self.assertRegex(notice(), r"prototype[^.]*adapted from his[^.]*\bprototype\b")

    def test_readme_skill_row(self):
        readme = read(os.path.join(ROOT, "README.md"))
        self.assertRegex(readme, r"(?m)^\| `prototype` \|")

    def test_no_issue_wording(self):
        for name in FILES:
            with self.subTest(file=name):
                self.assertNotRegex(read(os.path.join(DIR, name)), r"(?i)\bissues?\b")

    def test_no_throwaway_branch(self):
        for name in FILES:
            with self.subTest(file=name):
                self.assertNotRegex(read(os.path.join(DIR, name)), r"(?i)throwaway branch")


class LogicIsThePOC(unittest.TestCase):
    """R16.1, D28: the logic branch is the proof-of-concept flow."""

    def test_skill_and_logic_say_so(self):
        for name in ["SKILL.md", "LOGIC.md"]:
            with self.subTest(file=name):
                self.assertRegex(read(os.path.join(DIR, name)), r"(?i)proof[- ]of[- ]concept")


class PrototypesFolder(unittest.TestCase):
    """R16.2, D32: the folders and the .gitignore rule are stated."""

    def test_logic_goes_to_root_prototypes(self):
        self.assertIn("`prototypes/<slug>/`", read(os.path.join(DIR, "LOGIC.md")))

    def test_ui_goes_inside_the_app_with_throwaway_route(self):
        text = read(os.path.join(DIR, "UI.md"))
        self.assertIn("prototypes/<slug>/", text)
        self.assertIn("throwaway route", text)

    def test_gitignore_rule(self):
        self.assertRegex(read(os.path.join(DIR, "SKILL.md")), r"\.gitignore")


class Verdict(unittest.TestCase):
    """R16.3, D33: a settled choice is a D-id plus a HISTORY line naming the folder; a lesson is one line."""

    def test_verdict_rule(self):
        text = read(os.path.join(DIR, "SKILL.md"))
        self.assertIn("D-id", text)
        self.assertIn("HISTORY", text)
        self.assertIn("§ HISTORY entries", text)
        self.assertIn("§ IDs", text)

    def test_ends_with_offer_protocol(self):
        self.assertIn("§ Offer protocol", read(os.path.join(DIR, "SKILL.md")))


if __name__ == "__main__":
    unittest.main()
