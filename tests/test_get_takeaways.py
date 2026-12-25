"""Static checks for phase 07 task 04: the get-takeaways skill (R24.1, R24.2, D53).
They check the rules are written, not that Claude follows them.

Run: python3 -m unittest tests/test_get_takeaways.py
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "get-takeaways", "SKILL.md")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class ThreeLists(unittest.TestCase):
    """R24.1: three plain lists in chat, one line per item."""

    def setUp(self):
        self.text = read(SKILL)

    def test_frontmatter_name(self):
        self.assertRegex(self.text, r"\A---\nname: get-takeaways\n")

    def test_names_the_three_lists(self):
        for heading in ("Potential features", "Decisions", "Action items"):
            with self.subTest(heading=heading):
                self.assertIn(f"**{heading}**", self.text)

    def test_one_line_per_item(self):
        self.assertIn("one line per item", self.text)

    def test_empty_list_says_none(self):
        self.assertRegex(self.text, r"(?i)empty list says `none`")

    def test_rejected_idea_is_not_open(self):
        self.assertRegex(self.text, r"(?i)rejected[^.\n]*isn't listed as open")

    def test_an_idea_claude_raised_is_listed_with_the_mark(self):
        self.assertRegex(self.text, r"(?i)hasn't taken up is listed too, marked `\(AI-generated suggestion\)`")
        self.assertRegex(self.text, r"(?i)once the user adopts it, it's listed without the mark")
        self.assertRegex(self.text, r"(?i)didn't answer isn't a decision")

    def test_only_what_was_said(self):
        self.assertRegex(self.text, r"(?i)only what was said in this conversation")


class TouchesNoFiles(unittest.TestCase):
    """R24.2, D53: reads no docs, writes no files, no JUMPPOINT offer, no script."""

    def test_says_so(self):
        text = read(SKILL)
        self.assertIn("Read no file and write no file", text)
        self.assertRegex(text, r"(?i)no JUMPPOINT offer")

    def test_points_to_nothing_it_would_have_to_read(self):
        text = read(SKILL)
        for path in ("docs/", "templates/", "CLAUDE_PLUGIN_ROOT", "scripts/"):
            with self.subTest(path=path):
                self.assertNotIn(path, text)

    def test_folder_holds_only_the_skill(self):
        self.assertEqual(os.listdir(os.path.dirname(SKILL)), ["SKILL.md"])


class ReadmeRow(unittest.TestCase):
    def test_row_is_built_and_touches_nothing(self):
        row = re.search(r"^\| `get-takeaways` \|(.*)\|$", read(os.path.join(ROOT, "README.md")), re.M)
        self.assertIsNotNone(row)
        cells = [c.strip() for c in row.group(1).split("|")]
        self.assertEqual(cells[2:], ["Nothing", "`✅`"])
        self.assertTrue(cells[1].startswith("The conversation"))


if __name__ == "__main__":
    unittest.main()
