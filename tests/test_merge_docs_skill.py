"""merge-docs skill (phase 06 task 17, R19.1, R19.2, R19.5, D50, D51), tested at two seams:
static rules on skills/merge-docs/SKILL.md, and the scripts the skill runs (restructure's
layout check, the renumber script, the GLOSSARY clash command) against the two-set fixture.

- R19.2: the layout check tells a source in the pack's layout from one that isn't.
- D51: the live-phase and JUMPPOINT checks are asked before any change.
- R19.5: the clash command finds each term the two sets define differently.

Run: python3 -m unittest tests/test_merge_docs_skill.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAKE = os.path.join(ROOT, "tests", "make-merge-docs-fixture.sh")
INVENTORY = os.path.join(ROOT, "skills", "restructure", "scripts", "inventory.py")
MERGE = os.path.join(ROOT, "skills", "merge-docs", "scripts", "merge_docs.py")
SKILL = os.path.join(ROOT, "skills", "merge-docs", "SKILL.md")


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def steps(text):
    """[(number, body)] of the SKILL's `### N. Title` steps."""
    marks = list(re.finditer(r"^### (\d+)\. ", text, re.M))
    return [(m.group(1), text[m.start():(marks[i + 1].start() if i + 1 < len(marks) else len(text))])
            for i, m in enumerate(marks)]


class FixtureCase(unittest.TestCase):
    ARGS = ()

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "mono")
        r = run("bash", MAKE, self.repo, *self.ARGS)
        self.assertEqual(r.returncode, 0, r.stderr)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def layout(self, sub):
        r = run(sys.executable, INVENTORY, "--layout", os.path.join(self.repo, sub))
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()


class LayoutCheck(FixtureCase):
    """R19.2: both sets of the default fixture are in the pack's layout, flows included (D36)."""

    def test_flows_count_as_standard(self):
        self.assertEqual(self.layout("backend"), ["standard"])
        self.assertEqual(self.layout("frontend"), ["standard"])

    def test_a_stray_file_in_flows_is_still_outside(self):
        with open(os.path.join(self.repo, "backend", "docs", "flows", "Notes on flows.md"), "w") as f:
            f.write("# Notes\n\nx\n")
        self.assertEqual(self.layout("backend"),
                         ["not standard", "outside: docs/flows/Notes on flows.md"])


class NonstandardFixture(FixtureCase):
    """R19.2: with --nonstandard, the moved set holds a source outside the pack's layout."""
    ARGS = ("--nonstandard",)

    def test_frontend_is_not_standard_and_backend_is(self):
        self.assertEqual(self.layout("backend"), ["standard"])
        self.assertEqual(self.layout("frontend"), ["not standard", "outside: docs/design-notes.md"])


class GlossaryClashCommand(FixtureCase):
    """R19.5: after the renumber script, the SKILL's clash command names each clashing term once."""

    def test_names_user_only(self):
        r = run(sys.executable, MERGE, "--root", self.repo, "--keep", "backend/docs",
                "--move", "frontend/docs", "--date", "2026-12-07")
        self.assertEqual(r.returncode, 0, r.stderr)
        cmd = [l for l in read(SKILL).splitlines() if "uniq -d" in l]
        self.assertEqual(len(cmd), 1, "SKILL has one clash command line")
        out = run("bash", "-c", cmd[0], cwd=self.repo)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.split("\n")[:-1], ["User"])


class SkillRules(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL)
        self.steps = steps(self.text)

    def first_step(self, pattern):
        for num, body in self.steps:
            if re.search(pattern, body):
                return int(num)
        self.fail(f"no step matches {pattern!r}")

    def test_frontmatter(self):
        self.assertRegex(self.text, r"\A---\nname: merge-docs\ndescription: .+\n---\n")

    def test_checks_are_asked_before_any_change(self):
        """D51: layout, live phases and JUMPPOINT state are asked before restructure or the script run."""
        ask = self.first_step(r"(?si)live phase.*JUMPPOINT.*AskUserQuestion")
        body = dict(self.steps)[str(ask)]
        self.assertIn("inventory.py\" --layout", body)
        self.assertRegex(body, r"(?i)final say")
        self.assertRegex(body, r"(?i)change nothing|nothing is changed|write nothing")
        self.assertLess(ask, self.first_step(r"Skill tool.*restructure|restructure.*Skill tool"))
        self.assertLess(ask, self.first_step(r"merge_docs\.py\" --root"))

    def test_asks_which_set_keeps_its_ids_suggesting_the_larger(self):
        """D50."""
        keep = self.first_step(r"(?i)which set keeps its IDs")
        self.assertRegex(dict(self.steps)[str(keep)], r"(?i)larger.*Recommended|Recommended.*larger")
        self.assertLess(keep, self.first_step(r"merge_docs\.py\" --root"))

    def test_rename_branches_only_on_a_yes(self):
        self.assertRegex(self.text, r"(?i)--rename-branches.*only (on|when).*yes")

    def test_each_clashing_term_asked_one_by_one(self):
        """R19.5."""
        step = self.first_step(r"uniq -d")
        body = dict(self.steps)[str(step)]
        self.assertRegex(body, r"(?i)one question per term|one term at a time|one by one")
        self.assertRegex(body, r"(?i)one row per term")
        self.assertGreater(step, self.first_step(r"merge_docs\.py\" --root"))

    def test_questions_are_asked_even_when_answered_earlier(self):
        """R19.5's 'asked once' and D50: a headless run with answers given up front skipped the
        clash question, so the keep and clash steps say never to skip it."""
        for pattern in (r"(?i)which set keeps its IDs", r"uniq -d"):
            body = dict(self.steps)[str(self.first_step(pattern))]
            with self.subTest(step=pattern):
                self.assertRegex(body, r"(?i)never skip (the|a|this) question[^.]*even when the user (gave|answered)")

    def test_refreshes_jumppoint_through_the_offer_protocol(self):
        last = self.steps[-1][1]
        self.assertIn("§ Offer protocol", last)
        self.assertRegex(last, r"Never write `docs/JUMPPOINT\.md` yourself")

    def test_points_to_free_text_rule(self):
        self.assertIn("§ Free-text answers", self.text)

    def test_reads_history_only_by_grep(self):
        """N1.2."""
        self.assertNotRegex(self.text, r"(?i)read (docs/)?HISTORY(\.md)? whole")
        self.assertRegex(self.text, r"(?i)never read .*HISTORY")

    def test_id_count_grep_leaves_history_out(self):
        """N1.2: the ID-count grep scans the set but not its HISTORY."""
        greps = re.findall(r"`(grep -r[^`]*\[RNSXDOF\][^`]*)`", self.text)
        self.assertTrue(greps)
        for g in greps:
            self.assertIn("--exclude=HISTORY.md", g)

    def test_hands_restructure_its_documented_mode(self):
        """Restructure is told to run in its merge-docs mode, not to skip steps by number."""
        body = dict(self.steps)[str(self.first_step(r"Skill tool.*restructure|restructure.*Skill tool"))]
        self.assertNotRegex(body, r"steps? \d+ (to|–|-) ?\d+")
        self.assertIn("§ Run by merge-docs", body)
        rs = read(os.path.join(ROOT, "skills", "restructure", "SKILL.md"))
        m = re.search(r"^## Run by merge-docs\n(.*?)(?=^## |\Z)", rs, re.M | re.S)
        self.assertIsNotNone(m, "restructure has no `## Run by merge-docs` section")
        titles = re.findall(r"^### \d+\. (.+)$", rs, re.M)
        for title in titles[titles.index("Check") + 1:]:
            with self.subTest(title=title):
                self.assertIn(title, m.group(1))


if __name__ == "__main__":
    unittest.main()
