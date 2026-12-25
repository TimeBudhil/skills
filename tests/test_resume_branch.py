#!/usr/bin/env python3
"""Resume from a branch (phase 07 task 07: R9.6, R10.3, R2.10; D40, D61).

Runs the two scripts on fixtures from tests/make-resume-branch-fixture.sh, and checks the
skills and docs that call them.
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW_WINDOW = ROOT / "skills/update-jumppoint/scripts/new_window.py"
BRANCH_REF = ROOT / "skills/gather-jumppoint/scripts/branch_ref.py"
COMMAND = "/budhilthijm-skills:gather-jumppoint"


def read(rel):
    return (ROOT / rel).read_text()


def section(text, heading):
    return re.search(rf"^##+ {re.escape(heading)}\n(.*?)(?=^##+ |\Z)", text, re.M | re.S).group(1)


class Fixture(unittest.TestCase):
    kind = "local"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        subprocess.run(["bash", str(ROOT / "tests/make-resume-branch-fixture.sh"), tmp.name, self.kind],
                       check=True, capture_output=True)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True, text=True).stdout

    def run_script(self, script, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(script), *args], cwd=self.dir, env=env,
                              capture_output=True, text=True)


class NewWindowCommand(Fixture):
    """R9.6, D61."""

    def line(self, *args):
        r = self.run_script(NEW_WINDOW, *args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def edit(self):
        with open(self.dir / "docs/JUMPPOINT.md", "a") as f:
            f.write("\nmore\n")

    def test_default_branch_names_none(self):
        self.assertEqual(self.line(), f"New window: `{COMMAND}`")
        self.edit()
        self.assertEqual(self.line(), f"New window: `{COMMAND}`")

    def test_unmerged_branch_is_named(self):
        self.git("checkout", "-q", "phase/01-add")
        self.assertEqual(self.line(), f"New window: `{COMMAND} phase/01-add`")

    def test_uncommitted_on_its_branch_says_commit_first(self):
        self.git("checkout", "-q", "phase/01-add")
        self.edit()
        self.assertEqual(self.line(), "New window: commit docs/JUMPPOINT.md on phase/01-add first, "
                                      f"then `{COMMAND} phase/01-add`")

    def test_never_committed_jumppoint_says_commit_first(self):
        self.git("checkout", "-q", "no-jumppoint")
        (self.dir / "docs").mkdir(exist_ok=True)
        (self.dir / "docs/JUMPPOINT.md").write_text("# new\n")
        self.assertIn("first, then", self.line())

    def test_jumppoint_already_on_default_names_none(self):
        self.git("checkout", "-q", "-b", "side")
        self.assertEqual(self.line(), f"New window: `{COMMAND}`")

    def test_relay_passes_the_phase_branch(self):
        """implement-phase's worktree is detached at the tip and `land` commits, so no note."""
        self.git("checkout", "-q", "--detach", "phase/01-add")
        self.edit()
        self.assertEqual(self.line("--branch", "phase/01-add"), f"New window: `{COMMAND} phase/01-add`")


class BranchRef(Fixture):
    """R10.3."""

    def test_local_unpushed_branch(self):
        before = (self.git("rev-parse", "HEAD"), self.git("status", "--porcelain"))
        r = self.run_script(BRANCH_REF, "phase/01-add")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "refs/heads/phase/01-add"), r.stderr)
        self.assertEqual(before, (self.git("rev-parse", "HEAD"), self.git("status", "--porcelain")))

    def test_unknown_branch_is_named(self):
        for name in ("phase/09-nope", "phase/01-add~1"):
            r = self.run_script(BRANCH_REF, name)
            self.assertEqual(r.returncode, 3)
            self.assertIn(f"unknown branch {name}", r.stdout)

    def test_branch_without_jumppoint_is_named(self):
        r = self.run_script(BRANCH_REF, "no-jumppoint")
        self.assertEqual(r.returncode, 3)
        self.assertIn("no docs/JUMPPOINT.md on branch no-jumppoint", r.stdout)


class RemoteOnlyBranchRef(Fixture):
    """R10.3: the last fetched copy; origin's URL points nowhere, so a fetch would fail."""
    kind = "remote"

    def test_remote_tracking_ref(self):
        for name in ("phase/01-add", "origin/phase/01-add"):
            r = self.run_script(BRANCH_REF, name)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(r.stdout.strip(), "refs/remotes/origin/phase/01-add (last fetched copy)")
        self.assertFalse((self.dir / ".git/FETCH_HEAD").exists())


class Skills(unittest.TestCase):
    def test_update_jumppoint_last_line_carries_the_command(self):
        step = section(read("skills/update-jumppoint/SKILL.md"), "5. Check and report")
        self.assertIn("new_window.py", step)
        self.assertRegex(step, r"JUMPPOINT updated .*New window:")

    def test_relays_ask_for_the_command(self):
        self.assertRegex(section(read("templates/CONVENTIONS.md"), "Offer protocol"),
                         r"(?m)^\s*> .*one line.*new-window command")
        brief = section(read("skills/implement-phase/SKILL.md"), "5. JUMPPOINT on the phase branch")
        self.assertRegex(brief, r"(?m)^\s*> .*--branch phase/NN-slug")

    def test_gather_reads_from_the_branch(self):
        text = read("skills/gather-jumppoint/SKILL.md")
        for what in ("branch_ref.py", "git show <ref>:./docs/JUMPPOINT.md", "git grep"):
            self.assertIn(what, text)
        self.assertRegex(text, r"(?i)never .*(check|switch).*fetch")
        self.assertRegex(section(text, "4. Brief the user"),
                         r"(?i)from branch.*merged or checked out")


class Warnings(unittest.TestCase):
    """R2.10: both new-window warnings name the branch form."""

    def test_both_name_the_branch_form(self):
        for name, body in [("CONVENTIONS", section(read("templates/CONVENTIONS.md"), "Dev flow")),
                           ("README", section(read("README.md"), "When to open a new window"))]:
            with self.subTest(name):
                self.assertIn(f"{COMMAND} phase/NN-slug", body)


if __name__ == "__main__":
    unittest.main()
