"""amend, tested at the D20 seam: run its script on a throwaway fixture docs/
folder and check only the docs it leaves.

Run: python3 -m unittest tests/test_amend.py
"""
import os
import re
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

### R2: Beta `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | Users export their data | A CSV downloads | `⬜` |

## Non-functional

### N1: Speed

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| N1.1 | Pages load fast | Under 2 s |

## Stretch

- **S1: Dark mode**: a dark theme. _Why stretch:_ cosmetic
- **S2: Offline mode**: works without a network. _Why stretch:_ needs sync first

## Out-of-Scope

- **X1: Mobile app**: web only.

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


class QueueIdea(unittest.TestCase):
    """R11.4: one Stretch line and one HISTORY entry, no why asked for."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def queue(self, *extra):
        return self.fx.run("--queue", "--name", "CSV import", "--text", "load rows from a file", *extra)

    def test_adds_exactly_one_stretch_line_with_the_next_free_id(self):
        r = self.queue()
        self.assertEqual(r.returncode, 0, r.stderr)
        line = "- **S3: CSV import**: load rows from a file. _Why stretch:_ queued idea.\n"
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("needs sync first\n" + line, req)
        self.assertEqual(req.replace(line, "").replace("2026-02-02", "2026-01-01"), REQUIREMENTS)
        self.assertIn("queued S3", r.stdout)
        self.assertIn("history: ## 2026-02-02: Queued S3 (S3)", r.stdout)

    def test_adds_one_history_entry_saying_it_was_not_investigated(self):
        self.queue()
        added = self.fx.new_history()
        self.assertEqual(added.count("\n## "), 1, added)
        self.assertIn("\n## 2026-02-02: Queued S3 (S3)\n", added)
        self.assertIn("- **S3:** queued: CSV import: load rows from a file. "
                      "Added without investigation.\n", added)

    def test_an_id_only_history_has_is_not_reused(self):
        self.fx.write("HISTORY.md", HISTORY + "\n- **S7:** long gone.\n")
        self.assertIn("queued S8", self.queue().stdout)

    def test_dry_run_writes_nothing(self):
        r = self.queue("--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("S3 new: CSV import: load rows from a file", r.stdout)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)

    def test_a_queued_idea_needs_a_name_and_text(self):
        for args in (["--queue", "--text", "x"], ["--queue", "--name", "x"]):
            with self.subTest(args=args):
                self.assertEqual(self.fx.run(*args).returncode, 2)
                self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
                self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)


class AddChild(unittest.TestCase):
    """R11.5: one new child row under an existing capability."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def add(self, cap, *extra, criterion="A toast shows", why="Asked for"):
        args = ["--add-child", cap, "--text", "Users see a confirmation"]
        if criterion is not None:
            args += ["--new-criterion", criterion]
        if why is not None:
            args += ["--why", why]
        return self.fx.run(*args, *extra)

    def assert_refused(self, r, before=REQUIREMENTS):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), before)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)

    def test_takes_the_next_free_child_id_and_changes_no_other_row(self):
        r = self.add("R1")
        self.assertEqual(r.returncode, 0, r.stderr)
        row = "| R1.11 | Users see a confirmation | A toast shows | `⬜` |\n"
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("| Session ends | `⬜` |\n" + row, req)
        self.assertEqual(req.replace(row, "").replace("2026-02-02", "2026-01-01"), REQUIREMENTS)
        self.assertIn("added R1.11", r.stdout)
        added = self.fx.new_history()
        self.assertEqual(added.count("\n## "), 1, added)
        self.assertIn("\n## 2026-02-02: Added R1.11 (R1.11)\n", added)
        self.assertIn("- **R1.11:** new: Users see a confirmation | criterion: A toast shows. Asked for.\n", added)

    def test_retired_ids_are_counted(self):
        self.fx.write("HISTORY.md", HISTORY + "\n- **R2.4 old text:** gone\n")
        self.assertIn("added R2.5", self.add("R2").stdout)

    def test_a_table_without_status_gets_a_row_without_one(self):
        r = self.add("N1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| Under 2 s |\n| N1.2 | Users see a confirmation | A toast shows |\n",
                      self.fx.read("REQUIREMENTS.md"))

    def test_the_capability_tag_is_rolled_up_again(self):
        self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace("### R2: Beta `⬜`", "### R2: Beta `✅`").replace(
            "| A CSV downloads | `⬜` |", "| A CSV downloads | `✅` |"))
        self.assertEqual(self.add("R2").returncode, 0)
        self.assertIn("### R2: Beta `🟡`", self.fx.read("REQUIREMENTS.md"))

    def test_the_roll_up_leaves_retired_rows_out(self):
        self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace(
            "| A CSV downloads | `⬜` |",
            "| A CSV downloads | `⬜` |\n| R2.2 | _Retired 2026-01-01: dropped._ | | `✅` |"))
        self.assertEqual(self.add("R2").returncode, 0)
        self.assertIn("### R2: Beta `⬜`", self.fx.read("REQUIREMENTS.md"))

    def test_an_unknown_capability_is_refused(self):
        for cap in ("R9", "R1.1", "R", "S1"):
            with self.subTest(cap=cap):
                self.assert_refused(self.add(cap))

    def test_a_retired_capability_is_refused(self):
        req = REQUIREMENTS.replace("### R2: Beta `⬜`", "### R2: _Retired 2026-01-01: dropped._ `⬜`")
        self.fx.write("REQUIREMENTS.md", req)
        r = self.add("R2")
        self.assert_refused(r, before=req)
        self.assertIn("retired", r.stderr)

    def test_no_acceptance_criterion_is_refused(self):
        self.assert_refused(self.add("R1", criterion=None))
        self.assert_refused(self.add("R1", criterion="  "))

    def test_no_why_is_refused(self):
        self.assert_refused(self.add("R1", why=None))

    def test_dry_run_writes_nothing(self):
        r = self.add("R1", "--dry-run", why=None)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("R1.11 new: Users see a confirmation | criterion: A toast shows", r.stdout)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)


class AddCapability(unittest.TestCase):
    """R11.6: a new capability with its first child row."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def add(self, *extra, bucket="R", name="Gamma", text="Users import data",
            criterion="A file loads", why="Asked for"):
        args = ["--add-capability", bucket]
        for flag, value in (("--name", name), ("--text", text), ("--new-criterion", criterion), ("--why", why)):
            if value is not None:
                args += [flag, value]
        return self.fx.run(*args, *extra)

    def assert_refused(self, r, before=REQUIREMENTS):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), before)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)

    def block(self, cap, name):
        return (f"### {cap}: {name} `⬜`\n\n"
                "| ID | Requirement | Acceptance criterion | Status |\n"
                "|----|-------------|----------------------|--------|\n"
                f"| {cap}.1 | Users import data | A file loads | `⬜` |\n\n")

    def test_adds_the_next_free_capability_at_the_end_of_in_scope(self):
        r = self.add()
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn(self.block("R3", "Gamma") + "## Non-functional", req)
        self.assertEqual(req.replace(self.block("R3", "Gamma"), "").replace("2026-02-02", "2026-01-01"),
                         REQUIREMENTS)
        self.assertIn("added R3 (R3.1)", r.stdout)
        self.assertIn("history: ## 2026-02-02: Added R3 (R3, R3.1)", r.stdout)
        added = self.fx.new_history()
        self.assertEqual(added.count("\n## "), 1, added)
        self.assertIn("- **R3:** new capability: Gamma. Asked for.\n", added)
        self.assertIn("- **R3.1:** new: Users import data | criterion: A file loads. Asked for.\n", added)

    def test_a_non_functional_area(self):
        r = self.add(bucket="N")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(self.block("N2", "Gamma") + "## Stretch", self.fx.read("REQUIREMENTS.md"))

    def test_an_empty_bucket_loses_its_none_line(self):
        for bucket, heading in (("R", "In-Scope"), ("N", "Non-functional")):
            with self.subTest(bucket=bucket):
                empty = re.sub(rf"(^## {heading}\n).*?(?=^## )", r"\1\n_None._\n\n", REQUIREMENTS,
                               flags=re.M | re.S)
                self.fx.write("REQUIREMENTS.md", empty)
                self.fx.write("HISTORY.md", HISTORY)
                r = self.add(bucket=bucket)
                self.assertEqual(r.returncode, 0, r.stderr)
                body = self.fx.read("REQUIREMENTS.md").split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
                self.assertNotIn("_None._", body)
                self.assertRegex(body, rf"\A\n### {bucket}\d+: Gamma")

    def test_retired_ids_are_counted(self):
        self.fx.write("HISTORY.md", HISTORY + "\n- **R7.1 old text:** gone\n")
        self.assertIn("added R8 (R8.1)", self.add().stdout)

    def test_refusals_write_nothing(self):
        for kwargs in ({"bucket": "S"}, {"bucket": "R9"}, {"name": None}, {"text": "  "},
                       {"criterion": None}, {"why": None}, {"text": "a | b"}, {"name": "a\nb"}):
            with self.subTest(**kwargs):
                self.assert_refused(self.add(**kwargs))

    def test_runs_on_its_own(self):
        self.assert_refused(self.add("--queue"))

    def test_dry_run_writes_nothing(self):
        r = self.add("--dry-run", why=None)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("R3 new: Gamma", r.stdout)
        self.assertIn("R3.1 new: Users import data | criterion: A file loads", r.stdout)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)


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



# ---- bucket moves (task 02): new ID in the new bucket, old ID retired --------

class AmendMove(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def move_s2_to_r(self, *extra):
        return self.fx.run("--move", "S2", "R", "--name", "Offline mode", "--text", "Pages work without a network",
                           "--new-criterion", "A cached page opens offline", "--why", "Users asked", *extra)

    def test_stretch_to_in_scope_makes_a_new_capability(self):
        r = self.move_s2_to_r()
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("| R2.1 | Users export their data | A CSV downloads | `⬜` |\n\n"
                      "### R3: Offline mode `⬜`\n\n"
                      "| ID | Requirement | Acceptance criterion | Status |\n"
                      "|----|-------------|----------------------|--------|\n"
                      "| R3.1 | Pages work without a network | A cached page opens offline | `⬜` |\n\n"
                      "## Non-functional", req)

    def test_the_stretch_line_is_retired_with_a_pointer(self):
        self.move_s2_to_r()
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("\n- **S2: Offline mode**: _Retired 2026-02-02: moved to R3._\n", req)
        self.assertNotIn("works without a network", req)
        self.assertIn("\n- **S1: Dark mode**: a dark theme. _Why stretch:_ cosmetic\n", req)

    def test_move_appends_one_history_entry_with_the_old_text(self):
        r = self.move_s2_to_r()
        added = self.fx.new_history()
        self.assertEqual(added.count("\n## "), 1, added)
        self.assertIn("\n## 2026-02-02: Moved S2 to R3 (S2, R3)\n", added)
        self.assertIn("- **S2:** moved to R3. Users asked.\n", added)
        self.assertIn("- **S2 old text:** works without a network. _Why stretch:_ needs sync first\n", added)
        self.assertIn("- **R3:** new, from S2: Offline mode: Pages work without a network"
                      " | criterion: A cached page opens offline.\n", added)
        self.assertEqual(r.stdout.splitlines()[-2:], ["moved S2 to R3 (R3.1)",
                                                      "history: ## 2026-02-02: Moved S2 to R3 (S2, R3)"])

    def test_next_free_id_counts_ids_only_history_still_has(self):
        self.fx.write("HISTORY.md", HISTORY + "\n## 2026-01-05: Retired a row\n\n- **R5.2 old text:** gone\n")
        r = self.move_s2_to_r()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("### R6: Offline mode `⬜`", self.fx.read("REQUIREMENTS.md"))

    def test_stretch_into_an_existing_capability_makes_the_next_child(self):
        r = self.fx.run("--move", "S2", "R1", "--text", "Pages work without a network",
                        "--new-criterion", "A cached page opens offline", "--why", "Users asked")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("| R1.10 | Users sign out | Session ends | `⬜` |\n"
                      "| R1.11 | Pages work without a network | A cached page opens offline | `⬜` |\n", req)
        self.assertIn("- **S2: Offline mode**: _Retired 2026-02-02: moved to R1.11._", req)

    def test_a_new_child_rolls_its_capability_tag_up(self):
        done = REQUIREMENTS.replace("### R1: Alpha `🟡`", "### R1: Alpha `✅`").replace("`⬜` |\n| R1.10", "`✅` |\n| R1.10") \
            .replace("| Session ends | `⬜` |", "| Session ends | `✅` |")
        self.fx.write("REQUIREMENTS.md", done)
        self.fx.run("--move", "S2", "R1", "--text", "Offline", "--new-criterion", "Opens", "--why", "y")
        self.assertIn("### R1: Alpha `🟡`", self.fx.read("REQUIREMENTS.md"))

    def test_in_scope_child_to_stretch(self):
        r = self.fx.run("--move", "R1.2", "S", "--name", "Password reset", "--text",
                        "users reset their password. _Why stretch:_ sign-in first", "--why", "Not needed for launch")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("| R1.2 | _Retired 2026-02-02: moved to S3._ | Reset link arrives | `⬜` |", req)
        self.assertIn("- **S2: Offline mode**: works without a network. _Why stretch:_ needs sync first\n"
                      "- **S3: Password reset**: users reset their password. _Why stretch:_ sign-in first\n", req)
        self.assertIn("- **R1.2 old text:** Users reset their password | criterion: Reset link arrives\n",
                      self.fx.new_history())

    def test_out_of_scope_to_stretch(self):
        r = self.fx.run("--move", "X1", "S", "--name", "Mobile app", "--text", "a phone app. _Why stretch:_ later",
                        "--why", "Demand")
        self.assertEqual(r.returncode, 0, r.stderr)
        req = self.fx.read("REQUIREMENTS.md")
        self.assertIn("- **X1: Mobile app**: _Retired 2026-02-02: moved to S3._", req)
        self.assertIn("- **S3: Mobile app**: a phone app. _Why stretch:_ later\n", req)

    def test_into_a_non_functional_area_without_a_status_column(self):
        r = self.fx.run("--move", "S1", "N1", "--text", "Themes switch fast", "--new-criterion", "Under 100 ms",
                        "--why", "y")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| N1.1 | Pages load fast | Under 2 s |\n| N1.2 | Themes switch fast | Under 100 ms |\n",
                      self.fx.read("REQUIREMENTS.md"))

    def test_dry_run_shows_the_new_id_and_writes_nothing(self):
        r = self.move_s2_to_r("--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("S2 old: works without a network. _Why stretch:_ needs sync first", r.stdout)
        self.assertIn("S2 new: _Retired 2026-02-02: moved to R3._", r.stdout)
        self.assertIn("R3 new: Offline mode: Pages work without a network | criterion: A cached page opens offline",
                      r.stdout)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)


class AmendMoveRefusals(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def refused(self, *args):
        r = self.fx.run(*args)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.fx.read("REQUIREMENTS.md"), REQUIREMENTS)
        self.assertEqual(self.fx.read("HISTORY.md"), HISTORY)
        return r.stderr

    def test_same_bucket(self):
        self.refused("--move", "S1", "S", "--name", "n", "--text", "t", "--why", "y")

    def test_decisions_and_capability_headings_do_not_move(self):
        self.refused("--move", "D1", "S", "--name", "n", "--text", "t", "--why", "y")
        self.refused("--move", "R1", "S", "--name", "n", "--text", "t", "--why", "y")

    def test_unknown_target_capability(self):
        self.assertIn("R9", self.refused("--move", "S1", "R9", "--text", "t", "--new-criterion", "c", "--why", "y"))

    def test_missing_fields(self):
        self.refused("--move", "S1", "R", "--text", "t", "--new-criterion", "c", "--why", "y")  # no --name
        self.refused("--move", "S1", "R1", "--text", "t", "--why", "y")  # no --new-criterion
        self.refused("--move", "R1.2", "S", "--text", "t", "--why", "y")  # no --name

    def test_no_why(self):
        self.refused("--move", "S2", "R1", "--text", "t", "--new-criterion", "c")

    def test_retired_item(self):
        self.fx.write("REQUIREMENTS.md", REQUIREMENTS)
        self.fx.run("--move", "S2", "R1", "--text", "t", "--new-criterion", "c", "--why", "y")
        r = self.fx.run("--move", "S2", "R1", "--text", "t", "--new-criterion", "c", "--why", "y")
        self.assertEqual(r.returncode, 2)
        self.assertIn("retired", r.stderr)

    def test_move_and_change_in_one_run(self):
        self.refused("--move", "S2", "R1", "--text", "t", "--new-criterion", "c",
                     "--change", "D1", "x", "--why", "y")


# ---- propagation (task 02): references across PLAN and phase folders --------

PROPAGATE = os.path.join(ROOT, "skills", "amend", "scripts", "propagate.py")
UPDATE_STATUS = os.path.join(ROOT, "skills", "update-status", "scripts", "update_status.py")

PLAN = """# Fixture: Plan

_Last updated: 2026-01-01_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Alpha | R1 | N1.1 | none | `🟡` |
| 02 | Beta | R2 | none | 01 | `⬜` |

**Parallel:** none.

## 01: Alpha

- **Closes:** R1 (sign-in, reset, sign-out)
- **Why here:** first.
- **Done when:** a user signs in.
- **Phase doc:** [phases/01-alpha/phase.md](phases/01-alpha/phase.md)

## 02: Beta

- **Closes:** R2.1 (export)
- **Why here:** needs accounts.
- **Done when:** a CSV downloads.
- **Phase doc:** [phases/02-beta/phase.md](phases/02-beta/phase.md)

## Not planned

S1 and S2 wait for a later phase.
"""


def phase_doc(nn, name, closes, tag, story):
    return (f"# Phase {nn}: {name}\n\n_Written 2026-01-01 · closes {closes} · checks none · "
            f"decisions D1 · blocked by: none · status `{tag}`_\n\n## Problem Statement\n\n{story}\n")


def task_doc(nn, title, covers, status):
    return (f"# {nn}: {title}\n\n**What to build:** {title}.\n\n**Blocked by:** None (can start immediately)\n\n"
            f"**Covers:** {covers}\n\n**Status:** {status}\n\n- [ ] it works\n")


PHASE_FILES = {
    "phases/01-alpha/phase.md": phase_doc("01", "Alpha", "R1", "🟡", "Users sign in with email (R1.1)."),
    "phases/01-alpha/tasks/01-sign-in.md": task_doc(
        "01", "Sign in", "R1.1", "`🟡` in progress (branch `phase/01-alpha-t01`)"),
    "phases/01-alpha/tasks/02-reset.md": task_doc("02", "Reset", "R1.2", "`⬜` ready"),
    "phases/01-alpha/tasks/03-sign-out.md": task_doc("03", "Sign out", "R1.10", "`⬜` ready"),
    "phases/02-beta/phase.md": phase_doc("02", "Beta", "R2", "⬜", "Users export data (R2.1); signed in per R1.1."),
    "phases/02-beta/tasks/01-export.md": task_doc("01", "Export", "R2.1 (uses R1.1 sign-in)", "`⬜` ready"),
}

HEADING = "## 2026-02-02: Amended R1.1 (R1.1)"


class DocsFixture(Fixture):
    """REQUIREMENTS and HISTORY plus a PLAN with one started phase (01) and one
    unstarted phase (02), each with a phase doc and tasks."""

    def __init__(self):
        super().__init__()
        self.write("PLAN.md", PLAN)
        self.write("HISTORY.md", HISTORY + f"\n{HEADING}\n\n- **R1.1:** now: x. y.\n")
        for rel, text in PHASE_FILES.items():
            os.makedirs(os.path.dirname(os.path.join(self.docs, rel)), exist_ok=True)
            self.write(rel, text)

    def propagate(self, *args):
        return subprocess.run([sys.executable, PROPAGATE, "--docs", self.docs, *args],
                              capture_output=True, text=True)


class PropagateList(unittest.TestCase):
    """Without --flag, propagate lists the blast radius and writes nothing."""

    def setUp(self):
        self.fx = DocsFixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_lists_unstarted_to_update_and_started_to_flag(self):
        r = self.fx.propagate("--ids", "R1.1")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout.splitlines()
        self.assertIn("stale phase 01 (started): phases/01-alpha/phase.md", out)
        self.assertIn("stale task 01/01 (claimed): phases/01-alpha/tasks/01-sign-in.md", out)
        self.assertIn("update phase 02 (unstarted): phases/02-beta/phase.md", out)
        self.assertIn("update task 02/01 (unstarted): phases/02-beta/tasks/01-export.md", out)

    def test_an_unrelated_task_is_not_listed(self):
        out = self.fx.propagate("--ids", "R1.1").stdout
        self.assertNotIn("02-reset", out)
        self.assertNotIn("03-sign-out", out, "R1.1 must not match R1.10")

    def test_an_id_inside_a_range_is_a_reference(self):
        self.fx.write("phases/02-beta/phase.md", phase_doc("02", "Beta", "R2", "⬜", "Uses D1–D3 and D5-D7."))
        self.fx.write("phases/02-beta/tasks/01-export.md", task_doc("01", "Export", "R2.1", "`⬜` ready"))
        self.assertIn("update phase 02 (unstarted): phases/02-beta/phase.md",
                      self.fx.propagate("--ids", "D2").stdout.splitlines())
        self.assertIn("update phase 02 (unstarted): phases/02-beta/phase.md",
                      self.fx.propagate("--ids", "D6").stdout.splitlines())
        self.assertNotIn("update phase 02", self.fx.propagate("--ids", "D4").stdout)

    def test_a_hand_annotated_status_line_still_counts_as_claimed(self):
        self.fx.write("phases/02-beta/tasks/01-export.md", task_doc(
            "01", "Export", "R2.1", "`🔵` built, not verified (branch `b`): one check unverified"))
        out = self.fx.propagate("--ids", "R2.1").stdout.splitlines()
        self.assertIn("stale task 02/01 (claimed): phases/02-beta/tasks/01-export.md", out)

    def test_writes_nothing_without_flag(self):
        self.fx.propagate("--ids", "R1.1")
        for rel, text in PHASE_FILES.items():
            self.assertEqual(self.fx.read(rel), text)
        self.assertEqual(self.fx.read("PLAN.md"), PLAN)


class PropagateFlag(unittest.TestCase):
    def setUp(self):
        self.fx = DocsFixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def flag(self, *ids):
        return self.fx.propagate("--ids", ",".join(ids or ("R1.1",)), "--history", HEADING, "--flag")

    def test_started_phase_doc_gets_a_flag_line_at_the_top(self):
        r = self.flag()
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.fx.read("phases/01-alpha/phase.md").splitlines()
        self.assertEqual(lines[0], "# Phase 01: Alpha")
        self.assertTrue(lines[2].startswith("_Written "), "meta line stays the line under the title")
        self.assertEqual(lines[4], '**Stale:** R1.1 changed, see HISTORY entry "2026-02-02: Amended R1.1 (R1.1)". '
                                   "Reconcile this doc with it, then delete this line.")
        self.assertIn("flagged phase 01 (started): phases/01-alpha/phase.md", r.stdout.splitlines())

    def test_claimed_task_gets_a_flag_under_its_title(self):
        self.flag()
        lines = self.fx.read("phases/01-alpha/tasks/01-sign-in.md").splitlines()
        self.assertEqual(lines[0], "# 01: Sign in")
        self.assertTrue(lines[2].startswith("**Stale:** R1.1 changed"), lines[2])
        self.assertEqual(lines[3], "")

    def test_unstarted_docs_are_not_flagged(self):
        self.flag()
        self.assertEqual(self.fx.read("phases/02-beta/phase.md"), PHASE_FILES["phases/02-beta/phase.md"])
        self.assertEqual(self.fx.read("phases/02-beta/tasks/01-export.md"),
                         PHASE_FILES["phases/02-beta/tasks/01-export.md"])
        self.assertEqual(self.fx.read("phases/01-alpha/tasks/02-reset.md"),
                         PHASE_FILES["phases/01-alpha/tasks/02-reset.md"])

    def test_started_docs_are_otherwise_unchanged(self):
        self.flag()
        text = self.fx.read("phases/01-alpha/tasks/01-sign-in.md")
        flag = [l for l in text.splitlines() if l.startswith("**Stale:**")][0]
        self.assertEqual(text.replace(flag + "\n\n", ""), PHASE_FILES["phases/01-alpha/tasks/01-sign-in.md"])

    def test_flagging_twice_for_one_entry_adds_one_line(self):
        self.flag()
        r = self.flag()
        self.assertIn("already flagged phase 01 (started): phases/01-alpha/phase.md", r.stdout.splitlines())
        self.assertEqual(self.fx.read("phases/01-alpha/phase.md").count("**Stale:**"), 1)

    def test_flag_needs_the_history_heading(self):
        r = self.fx.propagate("--ids", "R1.1", "--flag")
        self.assertEqual(r.returncode, 2)
        self.assertIn("history", r.stderr.lower())

    def test_flag_refuses_a_heading_history_does_not_have(self):
        r = self.fx.propagate("--ids", "R1.1", "--history", "## 2026-02-03: Amended R1.1 (R1.1)", "--flag")
        self.assertEqual(r.returncode, 2)
        self.assertIn("HISTORY", r.stderr)
        self.assertEqual(self.fx.read("phases/01-alpha/phase.md"), PHASE_FILES["phases/01-alpha/phase.md"])

    def test_an_id_quoted_in_an_older_flag_is_no_reference(self):
        older = ('**Stale:** R2.1 changed, see HISTORY entry "2026-02-01: Amended R2.1, D9 (R2.1, D9)". '
                 "Reconcile this doc with it, then delete this line.")
        rels = ("phases/01-alpha/phase.md", "phases/01-alpha/tasks/01-sign-in.md")
        for rel in rels:
            title, rest = self.fx.read(rel).split("\n", 1)
            self.fx.write(rel, f"{title}\n\n{older}\n{rest}")
        before = [self.fx.read(rel) for rel in rels]
        r = self.flag("D9")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotRegex(r.stdout, r"flagged")
        self.assertEqual([self.fx.read(rel) for rel in rels], before)

    def test_update_status_keeps_the_flag(self):
        self.flag()
        r = subprocess.run([sys.executable, UPDATE_STATUS, "--docs", self.fx.docs, "--phase", "01",
                            "--task", "01", "--status", "built"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("**Stale:** R1.1 changed", self.fx.read("phases/01-alpha/tasks/01-sign-in.md"))
        self.assertIn("**Stale:** R1.1 changed", self.fx.read("phases/01-alpha/phase.md"))


class PropagateCoverage(unittest.TestCase):
    """to-plan's rule: every In-Scope R-id in exactly one phase (R4.1)."""

    def setUp(self):
        self.fx = DocsFixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def coverage(self):
        r = self.fx.propagate("--ids", "R1.1")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [l for l in r.stdout.splitlines() if l.startswith("coverage:")]

    def test_fixture_is_covered(self):
        self.assertEqual(self.coverage(), ["coverage: ok"])

    def test_a_new_capability_in_no_phase_is_reported(self):
        self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace(
            "## Non-functional", "### R3: Gamma `⬜`\n\n| ID | Requirement | Acceptance criterion | Status |\n"
            "|----|-------------|----------------------|--------|\n| R3.1 | x | y | `⬜` |\n\n## Non-functional"))
        self.assertEqual(self.coverage(), ["coverage: R3 in no phase"])

    def test_an_r_id_in_two_phases_is_reported(self):
        self.fx.write("PLAN.md", PLAN.replace("| 02 | Beta | R2 |", "| 02 | Beta | R2, R1.2 |"))
        self.assertEqual(self.coverage(), ["coverage: R1 in phases 01, 02"])

    def test_a_capability_split_by_children_is_covered_when_every_child_is(self):
        self.fx.write("PLAN.md", PLAN.replace("| 01 | Alpha | R1 |", "| 01 | Alpha | R1.1, R1.2 |")
                      .replace("| 02 | Beta | R2 |", "| 02 | Beta | R2, R1.10 |"))
        self.assertEqual(self.coverage(), ["coverage: ok"])
        self.fx.write("PLAN.md", PLAN.replace("| 01 | Alpha | R1 |", "| 01 | Alpha | R1.1, R1.2 |"))
        self.assertEqual(self.coverage(), ["coverage: R1.10 in no phase"])

    def add_row(self, rid, tag):
        """A row added after `R1.10`, as tweak's new child is."""
        head = REQUIREMENTS.index("### R2")
        req = REQUIREMENTS[:head].rstrip("\n") + f"\n| {rid} | new | check | `{tag}` |\n\n" + REQUIREMENTS[head:]
        self.fx.write("REQUIREMENTS.md", req)

    def test_a_built_row_counts_under_the_phase_listing_its_capability_or_its_children(self):
        """D64: PLAN isn't edited for tweak's rows."""
        by_children = PLAN.replace("| 01 | Alpha | R1 |", "| 01 | Alpha | R1.1, R1.2, R1.10 |")
        split = PLAN.replace("| 01 | Alpha | R1 |", "| 01 | Alpha | R1.1, R1.2 |").replace(
            "| 02 | Beta | R2 |", "| 02 | Beta | R2, R1.10 |")
        for tag in ("🔵", "✅"):
            for name, plan in (("capability", PLAN), ("children", by_children), ("split", split)):
                with self.subTest(tag=tag, plan=name):
                    self.add_row("R1.11", tag)
                    self.fx.write("PLAN.md", plan)
                    self.assertEqual(self.coverage(), ["coverage: ok"])

    def test_an_unstarted_or_partial_row_in_no_phase_is_still_reported(self):
        self.fx.write("PLAN.md", PLAN.replace("| 01 | Alpha | R1 |", "| 01 | Alpha | R1.1, R1.2, R1.10 |"))
        for tag in ("⬜", "🟡"):
            with self.subTest(tag=tag):
                self.add_row("R1.11", tag)
                self.assertEqual(self.coverage(), ["coverage: R1.11 in no phase"])

    def test_a_fully_built_capability_needs_no_phase(self):
        """PLAN orders work still to do."""
        self.fx.write("PLAN.md", PLAN.replace("| 02 | Beta | R2 |", "| 02 | Beta | none |"))
        for tag in ("🔵", "✅"):
            with self.subTest(tag=tag):
                self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace(
                    "| A CSV downloads | `⬜` |", f"| A CSV downloads | `{tag}` |"))
                self.assertEqual(self.coverage(), ["coverage: ok"])

    def test_a_capability_with_unbuilt_work_and_no_phase_is_reported(self):
        self.fx.write("PLAN.md", PLAN.replace("| 02 | Beta | R2 |", "| 02 | Beta | none |"))
        for tag in ("⬜", "🟡"):
            with self.subTest(tag=tag):
                self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace(
                    "| A CSV downloads | `⬜` |",
                    f"| A CSV downloads | `✅` |\n| R2.2 | more | check | `{tag}` |"))
                self.assertEqual(self.coverage(), ["coverage: R2 in no phase"])

    def test_a_retired_child_left_in_an_unstarted_phase_is_reported(self):
        self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace(
            "| R2.1 | Users export their data | A CSV downloads | `⬜` |",
            "| R2.1 | _Retired 2026-02-02: moved to S3._ | A CSV downloads | `⬜` |\n"
            "| R2.2 | Users import data | It loads | `⬜` |"))
        self.fx.write("PLAN.md", PLAN.replace("| 02 | Beta | R2 |", "| 02 | Beta | R2.1, R2.2 |"))
        self.assertEqual(self.coverage(), ["coverage: retired R2.1 still in unstarted phase 02"])


class MoveThenPropagate(unittest.TestCase):
    """A Stretch-to-In-Scope move adds an R-id, so coverage asks for a phase."""

    def setUp(self):
        self.fx = DocsFixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_new_r_id_needs_a_phase_and_the_not_planned_line_needs_an_update(self):
        r = self.fx.run("--move", "S2", "R", "--name", "Offline mode", "--text", "Pages work offline",
                        "--new-criterion", "A cached page opens", "--why", "Users asked")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = self.fx.propagate("--ids", "S2,R3").stdout.splitlines()
        self.assertIn("update PLAN Not planned", out)
        self.assertIn("coverage: R3 in no phase", out)
        self.fx.write("PLAN.md", PLAN.replace("| 02 | Beta | R2 |", "| 02 | Beta | R2, R3 |"))
        self.assertIn("coverage: ok", self.fx.propagate("--ids", "S2,R3").stdout.splitlines())

    def test_retiring_an_r_child_asks_for_it_to_leave_unstarted_phases(self):
        self.fx.write("PLAN.md", PLAN.replace("| 01 | Alpha | R1 |", "| 01 | Alpha | R1.1, R1.2, R1.10 |"))
        r = self.fx.run("--move", "R1.2", "S", "--name", "Reset", "--text", "reset. _Why stretch:_ later",
                        "--why", "Later")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = self.fx.propagate("--ids", "R1.2,S3").stdout.splitlines()
        # phase 01 is started, so it is frozen: flagged, not edited, and not a coverage problem
        self.assertIn("stale phase 01 (started): phases/01-alpha/phase.md", out)
        self.assertIn("coverage: ok", out)

class SkillStepsTest(unittest.TestCase):
    """N2.2: every step of amend's SKILL.md ends with a done-when check."""

    def test_every_step_has_a_done_when_check(self):
        with open(os.path.join(ROOT, "skills", "amend", "SKILL.md"), encoding="utf-8") as f:
            steps = f.read().split("## Steps\n", 1)[1].split("\n## ", 1)[0]
        for chunk in re.split(r"\n(?=\d+\. \*\*)", steps.strip()):
            self.assertIn("Done when", chunk, chunk[:40])


if __name__ == "__main__":
    unittest.main()
