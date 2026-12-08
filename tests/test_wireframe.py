"""Static checks on the wireframe skill (phase 06 task 15: R17.1, R17.2, R17.3, R21.5; D29, D32, D38).

The fixture-run half of R17.1 and R17.2 is tests/check-wireframe.py (run by tests/run-wireframe.sh).

Run: python3 -m unittest tests/test_wireframe.py
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "wireframe", "SKILL.md")
SKILLS = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class Exists(unittest.TestCase):
    def test_skill_and_frontmatter(self):
        text = read(SKILL)
        self.assertRegex(text, r"\A---\nname: wireframe\ndescription: .+\n---\n")

    def test_readme_skill_row(self):
        self.assertRegex(read(os.path.join(ROOT, "README.md")), r"(?m)^\| `wireframe` \|.*`✅` \|$")


class LowFidelity(unittest.TestCase):
    """R17.1, D29, D32: unstyled, Figma first, HTML in a gitignored root prototypes folder."""

    def setUp(self):
        self.text = read(SKILL)

    def test_no_styling_rule(self):
        self.assertRegex(self.text, r"(?i)greyscale")
        for word in ["colour", "font", "image"]:
            with self.subTest(word=word):
                self.assertRegex(self.text, rf"(?i)no {word}")

    def test_figma_first_html_fallback(self):
        self.assertRegex(self.text, r"(?i)any Figma MCP tool")
        self.assertIn("`prototypes/<slug>/`", self.text)
        self.assertRegex(self.text, r"(?i)project root")
        self.assertIn(".gitignore", self.text)
        self.assertRegex(self.text, r"(?i)git check-ignore")

    def test_cheaper_than_prototype(self):
        self.assertRegex(self.text, r"(?i)fewer tokens than prototype")


class LeavesOneHistoryLine(unittest.TestCase):
    """R17.2: the only docs/ change is one HISTORY entry with the link or folder and the flows."""

    def test_history_rule(self):
        text = read(SKILL)
        self.assertIn("§ HISTORY entries", text)
        self.assertRegex(text, r"(?i)exactly one HISTORY entry")
        self.assertRegex(text, r"(?i)nothing else in `docs/`")


class Offers(unittest.TestCase):
    """R17.2, R21.5, D38: offers to-flows (when a flow was settled) and grill-requirements."""

    def setUp(self):
        self.text = read(SKILL)

    def test_to_flows_offer_when_settled(self):
        self.assertRegex(self.text, r"(?i)offer to-flows[^.]*settled")

    def test_grill_requirements_offer(self):
        self.assertRegex(self.text, r"(?i)offer grill-requirements")

    def test_no_jumppoint_offer(self):
        """R17.2: a run leaves exactly one HISTORY entry in docs/, so wireframe makes no
        JUMPPOINT offer of its own (user decision, phase 06 review)."""
        self.assertNotIn("§ Offer protocol", self.text)
        self.assertNotRegex(self.text, r"run update-jumppoint|update JUMPPOINT now")
        self.assertNotRegex(self.text, r"(?m)^### \d+\. Offer JUMPPOINT")

    def test_conventions_names_the_exception(self):
        body = read(os.path.join(ROOT, "templates", "CONVENTIONS.md")).split("## Offer protocol", 1)[1]
        body = body.split("\n## ", 1)[0]
        self.assertRegex(body, r"wireframe's exception.*R17\.2")

    def test_free_text_pointer(self):
        self.assertIn("§ Free-text answers", self.text)


class Optional(unittest.TestCase):
    """R17.3, D29: no SKILL.md requires a wireframe run."""

    # A requirement word within four words of "wireframe", either side.
    WORDS = r"(?:requires?|required|must|needs?|before|first|gate[sd]?)"
    REQUIRE = re.compile(rf"(?i)\b{WORDS}\W+(?:\w+\W+){{0,4}}wireframe"
                         rf"|wireframe\w*\W+(?:\w+\W+){{0,4}}{WORDS}\b")

    def test_detector_catches_a_requirement(self):
        for bad in ["Run a wireframe first.", "This skill requires a wireframe run.",
                    "a wireframe is required before step 2"]:
            with self.subTest(bad=bad):
                self.assertRegex(bad, self.REQUIRE)

    def test_no_skill_requires_wireframe(self):
        for path in SKILLS:
            name = os.path.basename(os.path.dirname(path))
            if name == "wireframe":
                continue
            for line in read(path).splitlines():
                with self.subTest(skill=name, line=line[:80]):
                    self.assertNotRegex(line, self.REQUIRE)

    def test_wireframe_says_it_is_optional(self):
        self.assertRegex(read(SKILL), r"(?i)optional")


CHECK = os.path.join(ROOT, "tests", "check-wireframe.py")
GOOD = """<!doctype html><html><head><style>
section { display: grid; padding: 8px; border: 1px solid #888; background: #eee; margin: 4px; }
</style></head><body><a href="#list">Tasks</a>
<section id="list">Task list <a href="#edit">Edit</a></section>
<section id="edit">Edit form <a href="#list">Back</a></section></body></html>"""


def fixture(root, html, history_extra):
    """A before/after pair: git repo with docs/, then a run that wrote html and appended history."""
    import shutil
    import subprocess
    before, after = os.path.join(root, "before"), os.path.join(root, "after")
    os.makedirs(os.path.join(before, "docs"))
    with open(os.path.join(before, "docs", "HISTORY.md"), "w") as f:
        f.write("# H\n\n## 2026-12-01: start (R1)\n\n- **R1:** x.\n")
    with open(os.path.join(before, "docs", "REQUIREMENTS.md"), "w") as f:
        f.write("# R\n")
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                ["git", "-c", "user.name=f", "-c", "user.email=f@x.invalid", "commit", "-qm", "f"]):
        subprocess.run(cmd, cwd=before, check=True)
    shutil.copytree(before, after)
    os.makedirs(os.path.join(after, "prototypes", "tasks"))
    with open(os.path.join(after, "prototypes", "tasks", "index.html"), "w") as f:
        f.write(html)
    with open(os.path.join(after, ".gitignore"), "w") as f:
        f.write("prototypes/\n")
    with open(os.path.join(after, "docs", "HISTORY.md"), "a") as f:
        f.write(history_extra)
    return before, after


class FixtureChecker(unittest.TestCase):
    """The fixture-run checker (R17.1, R17.2) passes a clean run and fails each breach."""

    ENTRY = "\n## 2026-12-07: Wireframe tasks (no IDs)\n\n- prototypes/tasks/ settled Edit a task.\n"

    def run_check(self, html, history=None):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            before, after = fixture(d, html, self.ENTRY if history is None else history)
            return subprocess.run(["python3", CHECK, before, after], capture_output=True, text=True)

    def test_clean_run_passes(self):
        r = self.run_check(GOOD)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_styling_fails(self):
        for bad in ['<p style="color: #c00">x</p>', "<style>p{font-family:serif}</style>",
                    '<img src="a.png">', "<style>div{background:url(a.png)}</style>",
                    "<style>div{background: rgb(10, 20, 30)}</style>", "<svg></svg>"]:
            with self.subTest(bad=bad):
                self.assertNotEqual(self.run_check(GOOD.replace("<body>", "<body>" + bad)).returncode, 0)

    def test_hex_like_anchor_is_not_a_colour(self):
        html = GOOD.replace('<a href="#list">Tasks</a>', '<a href="#add">Add</a><a href="#bad">Bad</a>')
        r = self.run_check(html)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_two_history_entries_fail(self):
        self.assertNotEqual(self.run_check(GOOD, self.ENTRY + self.ENTRY).returncode, 0)

    def test_no_history_entry_fails(self):
        self.assertNotEqual(self.run_check(GOOD, "").returncode, 0)


if __name__ == "__main__":
    unittest.main()
