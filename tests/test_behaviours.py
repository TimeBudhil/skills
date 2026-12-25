"""R5.4, D59: a phase doc has a Behaviours section of edge cases, not user stories.

The checker (tests/check-phase-doc.py) is run through its command line on throwaway
projects; the rest are static checks on the template, the skills and the README.

Run: python3 -m unittest tests/test_behaviours.py
"""
import glob
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(ROOT, "tests", "check-phase-doc.py")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def template_skeleton():
    return re.search(r"```markdown\n(.*?)\n```", read("templates", "PHASE.md"), re.S).group(1)


def phase_doc(behaviours):
    """A phase doc with the template's headings and the given Behaviours body."""
    labels = "\n".join(f"- **{label}** x (R1.1)." for label in
                       re.findall(r"^- \*\*([^*]+)\*\*", template_skeleton(), re.M)
                       if label in ("Seam:", "Fixtures:", "Checks:",
                                    "Acceptance for the phase:", "Prior art:"))
    bodies = {"## Behaviours": behaviours,
              "## Implementation Decisions": "- **Store:** a file (D1).",
              "## Testing Decisions": labels}
    out = ["# Phase 01: First", "",
           "_Written 2026-01-01 · closes R1 · checks N1.1 · decisions D1 · blocked by: none · status `⬜`_"]
    for h in re.findall(r"^## .+$", template_skeleton(), re.M):
        out += ["", h, "", bodies.get(h, "_None._")]
    return "\n".join(out) + "\n"


class Checker(unittest.TestCase):
    def run_checker(self, behaviours):
        with tempfile.TemporaryDirectory() as fx:
            files = {
                "docs/PLAN.md": "| # | Name | Closes | Checks | Blocked by | Status |\n"
                                "|---|---|---|---|---|---|\n"
                                "| 01 | First | R1 | N1.1 | none | `⬜` |\n",
                "docs/REQUIREMENTS.md": "| R1.1 | Save a note | It is saved | `⬜` |\n\n"
                                        "- **D1:** Notes live in one file.\n",
                "docs/phases/01-first/phase.md": phase_doc(behaviours),
            }
            for rel, text in files.items():
                path = os.path.join(fx, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            return subprocess.run([sys.executable, CHECKER, fx, "01"], capture_output=True, text=True)

    def assertPasses(self, behaviours):
        r = self.run_checker(behaviours)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def assertFailsOnBehaviours(self, behaviours):
        r = self.run_checker(behaviours)
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(len(fails), 1, r.stdout)
        self.assertIn("Behaviours", fails[0])

    def test_lines_that_name_an_r_id_pass_with_group_labels(self):
        self.assertPasses("Only what the rows leave out.\n\n**notes**\n\n- An empty note is refused (R1.1).\n"
                          "- With no file, one is made (R1, N1.1).")

    def test_none_passes(self):
        self.assertPasses("_None._")

    def test_line_without_r_id_fails(self):
        self.assertFailsOnBehaviours("- An empty note is refused (R1.1).\n- A long note is cut (D1).")

    def test_numbered_line_without_r_id_fails(self):
        self.assertFailsOnBehaviours("- An empty note is refused (R1.1).\n1. A long note is cut.")

    def test_prose_alone_fails(self):
        self.assertFailsOnBehaviours("An empty note is refused (R1.1).")

    def test_empty_section_fails(self):
        self.assertFailsOnBehaviours("")

    def test_none_beside_a_line_fails(self):
        self.assertFailsOnBehaviours("_None._\n\n- An empty note is refused (R1.1).")

    def test_phase_07_doc_passes(self):
        if not glob.glob(os.path.join(ROOT, "docs", "phases", "07-*", "phase.md")):
            self.skipTest("phase 07 is archived")
        r = subprocess.run([sys.executable, CHECKER, ROOT, "07"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Pack(unittest.TestCase):
    def test_template_heading(self):
        headings = re.findall(r"^## (.+)$", template_skeleton(), re.M)
        self.assertEqual(headings[1:4], ["Solution", "Behaviours", "Implementation Decisions"])
        self.assertNotIn("User Stories", headings)

    def test_template_rules_say_what_a_line_holds(self):
        rule = re.search(r"^- \*\*Behaviours:\*\*.*$", read("templates", "PHASE.md"), re.M)
        self.assertTrue(rule, "no Behaviours rule")
        for part in ("edge case", "R rows don't already state", "R-id", "`_None._`"):
            with self.subTest(part=part):
                self.assertIn(part, rule.group(0))

    def test_no_user_stories_left(self):
        paths = [os.path.join(ROOT, "README.md")]
        for folder in ("skills", "templates"):
            for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                paths += [os.path.join(base, f) for f in files]
        hits = [os.path.relpath(p, ROOT) for p in paths
                if re.search(r"user[- ]stor|\bstor(y|ies)\b", read(p), re.I)]
        self.assertEqual(hits, [])

    def test_to_phase_doc_writes_counts_and_searches_behaviours(self):
        text = read("skills", "to-phase-doc", "SKILL.md")
        self.assertIn("- **Behaviours:**", text)
        self.assertIn("number of behaviours", text)
        missing = re.search(r"^\*\*Missing decisions\.\*\*.*$", text, re.M).group(0)
        self.assertIn("Behaviours", missing)

    def test_to_tasks_takes_edge_cases_from_behaviours(self):
        self.assertRegex(read("skills", "to-tasks", "SKILL.md"), r"edge cases.*Behaviours")


if __name__ == "__main__":
    unittest.main()
