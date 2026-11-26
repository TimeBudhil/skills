"""amend, tested at the D20 seam: run its script on a throwaway fixture docs/
folder and check only the docs it leaves.

Run: python3 -m unittest tests/test_amend.py
"""
import os
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "amend", "scripts", "amend.py")

REQUIREMENTS = """# Fixture: Requirements

_Last updated: 2026-01-01_

## In-Scope

### R1: Alpha `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Users sign in with email | Sign-in works with a valid email | `✅` |
| R1.2 | Users reset their password | Reset link arrives | `⬜` |
| R1.10 | Users sign out | Session ends | `⬜` |

## Non-functional

### N1: Speed

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| N1.1 | Pages load fast | Under 2 s |

## Stretch

- **S1: Dark mode**: a dark theme. _Why stretch:_ cosmetic

## Decisions

- **D1:** Store users in SQLite.
- **D2:** Ship as a single binary.
"""

HISTORY = """# Fixture: History

Append-only, newest at bottom. Not read by default; grep by ID.

## 2026-01-01: First grill (D1, D2)

- **D1:** Store users in SQLite. Small scale. Rejected: Postgres.
"""


class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.docs = os.path.join(self.tmp.name, "docs")
        os.makedirs(self.docs)
        self.write("REQUIREMENTS.md", REQUIREMENTS)
        self.write("HISTORY.md", HISTORY)

    def write(self, rel, text):
        with open(os.path.join(self.docs, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.docs, rel), encoding="utf-8") as f:
            return f.read()

    def run(self, *args):
        return subprocess.run([sys.executable, SCRIPT, "--docs", self.docs,
                               "--date", "2026-02-02", *args],
                              capture_output=True, text=True)

    def new_history(self):
        """What the run appended (the fixture's HISTORY must be a prefix)."""
        text = self.read("HISTORY.md")
        assert text.startswith(HISTORY), "existing HISTORY text was changed"
        return text[len(HISTORY):]


class AmendRequirementRow(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_row_text_changes_in_place_and_keeps_its_id(self):
        r = self.fx.run("--change", "R1.1", "Users sign in with email or a passkey",
                        "--why", "Passkeys were asked for")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("| R1.1 | Users sign in with email or a passkey | Sign-in works with a valid email | `✅` |", req)
        self.assertNotIn("| R1.1 | Users sign in with email |", req)
        # Nothing else moved: the other rows and the order are as they were.
        self.assertEqual(req.replace("Users sign in with email or a passkey", "Users sign in with email")
                         .replace("_Last updated: 2026-02-02_", "_Last updated: 2026-01-01_"), REQUIREMENTS)

    def test_criterion_can_change_too(self):
        r = self.fx.run("--change", "R1.2", "Users reset their password by email",
                        "--criterion", "R1.2", "Reset link arrives within 1 minute",
                        "--why", "Timing bar was missing")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| R1.2 | Users reset their password by email | Reset link arrives within 1 minute | `⬜` |",
                      self.fx.read("REQUIREMENTS.md"))

    def test_last_updated_moves_to_the_amend_date(self):
        self.fx.run("--change", "R1.2", "x", "--why", "y")
        self.assertIn("_Last updated: 2026-02-02_", self.fx.read("REQUIREMENTS.md"))

    def test_row_without_a_status_column_changes_too(self):
        r = self.fx.run("--change", "N1.1", "Pages load within budget", "--criterion", "N1.1", "Under 1 s",
                        "--why", "Faster target")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n| N1.1 | Pages load within budget | Under 1 s |\n", self.fx.read("REQUIREMENTS.md"))

    def test_r1_1_does_not_match_r1_10(self):
        self.fx.run("--change", "R1.1", "changed", "--why", "y")
        self.assertIn("| R1.10 | Users sign out | Session ends | `⬜` |", self.fx.read("REQUIREMENTS.md"))


class AmendHistoryEntry(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_one_entry_with_old_text_new_text_and_why(self):
        r = self.fx.run("--change", "R1.1", "Users sign in with email or a passkey",
                        "--why", "Passkeys were asked for")
        self.assertEqual(r.returncode, 0, r.stderr)
        added = self.fx.new_history()
        self.assertEqual(added.count("\n## "), 1, added)
        self.assertIn("\n## 2026-02-02: Amended R1.1 (R1.1)\n", added)
        self.assertIn("- **R1.1:** now: Users sign in with email or a passkey. Passkeys were asked for.\n", added)
        self.assertIn("- **R1.1 old text:** Users sign in with email\n", added)

    def test_changed_criterion_records_both_texts(self):
        self.fx.run("--change", "R1.2", "Users reset their password",
                    "--criterion", "R1.2", "Reset link arrives within 1 minute", "--why", "Timing")
        added = self.fx.new_history()
        self.assertIn("- **R1.2:** now: Users reset their password | criterion: Reset link arrives within 1 minute. Timing.\n", added)
        self.assertIn("- **R1.2 old text:** Users reset their password | criterion: Reset link arrives\n", added)

    def test_rejected_alternatives_are_recorded_when_given(self):
        self.fx.run("--change", "D2", "Ship as a container image.", "--why", "Deploy target changed",
                    "--rejected", "a binary per OS")
        self.assertIn("- **D2:** now: Ship as a container image. Deploy target changed. Rejected: a binary per OS.\n",
                      self.fx.new_history())

    def test_several_ids_in_one_run_make_one_entry(self):
        r = self.fx.run("--change", "R1.2", "Reset by email", "--change", "D1", "Store users in Postgres.",
                        "--why", "Scale grew")
        self.assertEqual(r.returncode, 0, r.stderr)
        added = self.fx.new_history()
        self.assertEqual(added.count("\n## "), 1, added)
        self.assertIn("\n## 2026-02-02: Amended R1.2, D1 (R1.2, D1)\n", added)
        self.assertIn("- **R1.2 old text:** Users reset their password\n", added)
        self.assertIn("- **D1 old text:** Store users in SQLite.\n", added)

    def test_history_is_appended_without_being_read(self):
        # A write-only HISTORY: any read of it fails, an append still works.
        path = os.path.join(self.fx.docs, "HISTORY.md")
        os.chmod(path, stat.S_IWUSR)
        self.addCleanup(os.chmod, path, stat.S_IRUSR | stat.S_IWUSR)
        r = self.fx.run("--change", "D2", "Ship as a container image.", "--why", "Deploy target changed")
        self.assertEqual(r.returncode, 0, r.stderr)
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
        self.assertIn("- **D2 old text:** Ship as a single binary.\n", self.fx.new_history())


class AmendBulletItems(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_decision_line_changes_in_place(self):
        r = self.fx.run("--change", "D1", "Store users in Postgres.", "--why", "Scale grew")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("\n- **D1:** Store users in Postgres.\n", req)
        self.assertIn("\n- **D2:** Ship as a single binary.\n", req)

    def test_named_bullet_keeps_its_id_and_name(self):
        r = self.fx.run("--change", "S1", "a dark theme and high contrast. _Why stretch:_ cosmetic",
                        "--why", "Accessibility")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n- **S1: Dark mode**: a dark theme and high contrast. _Why stretch:_ cosmetic\n",
                      self.fx.read("REQUIREMENTS.md"))


class AmendRefusals(unittest.TestCase):
    """A refused run writes nothing to either doc."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def assert_untouched(self):
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)

    def test_no_why_is_refused(self):
        r = self.fx.run("--change", "R1.1", "changed")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("why", r.stderr.lower())
        self.assert_untouched()

    def test_blank_why_is_refused(self):
        r = self.fx.run("--change", "R1.1", "changed", "--why", "  ")
        self.assertNotEqual(r.returncode, 0)
        self.assert_untouched()

    def test_unknown_id_is_refused(self):
        r = self.fx.run("--change", "R9.9", "changed", "--why", "y")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("R9.9", r.stderr)
        self.assert_untouched()

    def test_one_unknown_id_refuses_the_whole_run(self):
        r = self.fx.run("--change", "R1.1", "changed", "--change", "D9", "x", "--why", "y")
        self.assertNotEqual(r.returncode, 0)
        self.assert_untouched()

    def test_pipe_in_a_table_row_is_refused(self):
        r = self.fx.run("--change", "R1.1", "email | passkey", "--why", "y")
        self.assertNotEqual(r.returncode, 0)
        self.assert_untouched()

    def test_missing_history_is_refused(self):
        os.remove(os.path.join(self.fx.docs, "HISTORY.md"))
        r = self.fx.run("--change", "R1.1", "changed", "--why", "y")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)

    def test_dry_run_prints_old_and_new_and_writes_nothing(self):
        r = self.fx.run("--change", "R1.1", "Users sign in with a passkey", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("R1.1 old: Users sign in with email", r.stdout)
        self.assertIn("R1.1 new: Users sign in with a passkey", r.stdout)
        self.assert_untouched()


if __name__ == "__main__":
    unittest.main()
