"""stretch (R15), tested at two seams (D47): its listing script on a fixture
REQUIREMENTS.md, and static rules on its SKILL.md.

Run: python3 -m unittest tests/test_stretch.py
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "stretch", "scripts", "stretch.py")
SKILL = os.path.join(ROOT, "skills", "stretch", "SKILL.md")

HEAD = """# Fixture: Requirements

_Last updated: 2026-01-01_

## In-Scope

### R1: Alpha `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Users sign in | Sign-in works | `⬜` |

## Stretch

"""
TAIL = """
## Out-of-Scope

- **X1: Mobile app**: web only. Not S9.

## Decisions

- **D1:** Store users in SQLite.
"""
LIVE = """- **S1: Dark mode**: a dark theme. _Why stretch:_ cosmetic.
- **S2:** _Retired 2026-02-01: moved to R2._
- **S3: Better search**. _Why stretch:_ needs an index first.

_Queued ideas: not investigated yet._

- **S4: Offline mode**: works without a network. _Why stretch:_ queued idea.
"""
NONE = """- **S1:** _Retired 2026-02-01: moved to R2._
"""


def run(text):
    """Write a fixture docs/REQUIREMENTS.md, run the script on it; return (proc, before, after)."""
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "docs"))
    path = os.path.join(d, "docs", "REQUIREMENTS.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    snap = lambda: {n: hashlib.sha1(open(os.path.join(d, "docs", n), "rb").read()).hexdigest()
                    for n in sorted(os.listdir(os.path.join(d, "docs")))}
    before = snap()
    proc = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True)
    return proc, before, snap()


class Listing(unittest.TestCase):
    """R15.1: every live S item, with its line and why stretch; read-only."""

    def setUp(self):
        self.proc, self.before, self.after = run(HEAD + LIVE + TAIL)
        self.out = self.proc.stdout

    def test_names_every_live_s_id_with_its_line(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stderr)
        lines = (HEAD + LIVE).splitlines()
        for sid, name, why in [("S1", "Dark mode", "cosmetic."),
                               ("S3", "Better search", "needs an index first."),
                               ("S4", "Offline mode", "queued idea.")]:
            num = next(i + 1 for i, l in enumerate(lines) if l.startswith(f"- **{sid}"))
            with self.subTest(sid=sid):
                m = re.search(rf"(?m)^- {sid} \(line {num}\): (.*)$", self.out)
                self.assertIsNotNone(m, self.out)
                self.assertIn(name, m.group(1))
                self.assertIn(f"Why stretch: {why}", m.group(1))

    def test_skips_retired_items_and_other_sections(self):
        self.assertNotRegex(self.out, r"\bS2\b")
        self.assertNotIn("S9", self.out)
        self.assertNotIn("X1", self.out)
        self.assertEqual(len(re.findall(r"(?m)^- S\d+ ", self.out)), 3)

    def test_changes_no_file(self):
        self.assertEqual(self.before, self.after)


class NoLiveItems(unittest.TestCase):
    """R15.1: with no live S items it says so."""

    def test_says_none(self):
        proc, before, after = run(HEAD + NONE + TAIL)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("No live Stretch items.", proc.stdout)
        self.assertNotRegex(proc.stdout, r"(?m)^- S\d+")
        self.assertEqual(before, after)

    def test_empty_section_says_none(self):
        proc, _, _ = run(HEAD + TAIL)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("No live Stretch items.", proc.stdout)


class Refusals(unittest.TestCase):
    def test_no_stretch_section_exits_2(self):
        proc, _, _ = run(HEAD.replace("## Stretch\n", "") + TAIL)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("Stretch", proc.stderr)

    def test_missing_file_exits_2(self):
        proc = subprocess.run([sys.executable, SCRIPT, "/nonexistent/docs/REQUIREMENTS.md"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


class SkillRules(unittest.TestCase):
    """R15.1 (section read only, read-only) and R15.2 (promotion goes through amend), static."""

    def setUp(self):
        with open(SKILL, encoding="utf-8") as f:
            self.text = f.read()

    def test_frontmatter_name(self):
        self.assertRegex(self.text, r"\A---\nname: stretch\ndescription: .+\n---\n")

    def test_reads_requirements_only_through_the_section_script(self):
        self.assertIn('stretch.py" docs/REQUIREMENTS.md', self.text)
        self.assertIn("Never read it whole", self.text)
        # no instruction that reads the file whole
        self.assertNotRegex(self.text, r"\b(cat|less|more)\b[^|;&\n]*REQUIREMENTS\.md")
        self.assertNotRegex(self.text, r"(?i)read `?docs/REQUIREMENTS\.md`? whole")

    def test_writes_nothing_itself(self):
        self.assertIn("never writes", self.text)
        self.assertNotIn("amend.py", self.text)  # amend runs its own script, not stretch

    def test_promotion_goes_to_amend_as_a_bucket_move(self):
        self.assertIn("amend", self.text)
        self.assertRegex(self.text, r"Stretch to In-Scope")

    def test_states_the_none_case(self):
        self.assertIn("No live Stretch items.", self.text)


if __name__ == "__main__":
    unittest.main()
