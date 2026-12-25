"""update-status, tested at the D20 seam: run it on a throwaway fixture docs/
folder and check only the docs it leaves.

Run: python3 -m unittest tests/test_update_status.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "update-status", "scripts", "update_status.py")
TASK_TEMPLATE = os.path.join(ROOT, "templates", "TASK.md")


def task_skeleton():
    """The fenced skeleton from templates/TASK.md."""
    with open(TASK_TEMPLATE, encoding="utf-8") as f:
        text = f.read()
    return re.search(r"```markdown\n(.*?)```", text, re.S).group(1)


def make_task(num, title, covers, blocked="None (can start immediately)"):
    s = task_skeleton()
    s = s.replace("<NN>", num).replace("<Title>", title)
    s = re.sub(r"\*\*What to build:\*\* .*", "**What to build:** fixture task.", s)
    s = re.sub(r"\*\*Blocked by:\*\* .*", f"**Blocked by:** {blocked}", s)
    s = re.sub(r"\*\*Covers:\*\* .*", f"**Covers:** {covers}", s)
    s = re.sub(r"\*\*Status:\*\* .*", "**Status:** `⬜` ready", s)
    s = re.sub(r"\n_Unverified:_.*\n", "\n", s)
    return s


REQUIREMENTS = """# Fixture: Requirements

## In-Scope

### R1: Alpha `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | one | check | `⬜` |
| R1.2 | two | check | `⬜` |

### R2: Beta `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | three | check | `✅` |

## Non-functional

### N1: Speed `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | fast | measure | `⬜` |
"""

PLAN = """# Fixture: Plan

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | First | R1 | N1.1 | none | `⬜` |
| 02 | Second | R2 | none | 01 | `⬜` |
"""

PHASE = ("# Phase 01: First\n\n_Written 2026-01-01 · closes R1 · checks N1.1 · decisions none"
         " · blocked by: none · status `⬜`_\n\n## Problem Statement\n\nx\n")

JUMPPOINT = "# Fixture: Jumppoint\n\nRead this first. Next: [phase 01](phases/01-first/phase.md)\n"

T1 = "phases/01-first/tasks/01-one.md"
T2 = "phases/01-first/tasks/02-two.md"


class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.docs = os.path.join(self.tmp.name, "docs")
        os.makedirs(os.path.join(self.docs, "phases", "01-first", "tasks"))
        self.write("REQUIREMENTS.md", REQUIREMENTS)
        self.write("PLAN.md", PLAN)
        self.write("JUMPPOINT.md", JUMPPOINT)
        self.write("phases/01-first/phase.md", PHASE)
        self.write(T1, make_task("01", "One", "R1.1, N1.1"))
        self.write(T2, make_task("02", "Two", "R1.1 (part: edge), R1.2", "01"))

    def write(self, rel, text):
        with open(os.path.join(self.docs, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.docs, rel), encoding="utf-8") as f:
            return f.read()

    def read_bytes(self, rel):
        with open(os.path.join(self.docs, rel), "rb") as f:
            return f.read()

    def run(self, *args):
        return subprocess.run([sys.executable, SCRIPT, "--docs", self.docs, *args],
                              capture_output=True, text=True)

    def set(self, task, status, branch=None, *extra):
        args = ["--phase", "01", "--task", task, "--status", status]
        if branch:
            args += ["--branch", branch]
        return self.run(*args, *extra)

    def status_line(self, task_rel):
        return re.search(r"^\*\*Status:\*\* .*$", self.read(task_rel), re.M).group(0)

    def row_tag(self, rid):
        m = re.search(rf"^\| {re.escape(rid)} \|.*\| `(.)` \|$", self.read("REQUIREMENTS.md"), re.M)
        return m.group(1)

    def heading_tag(self, cap):
        return re.search(rf"^### {cap}: .* `(.)`$", self.read("REQUIREMENTS.md"), re.M).group(1)

    def plan_tag(self, nn):
        return re.search(rf"^\| {nn} \|.*\| `(.)` \|$", self.read("PLAN.md"), re.M).group(1)


class TaskStatusAndClaims(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_claiming_a_ready_task_writes_in_progress_and_branch(self):
        r = self.fx.set("01", "in-progress", "feat-a")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.fx.status_line(T1), "**Status:** `🟡` in progress (branch `feat-a`)")

    def test_second_claim_is_refused_with_the_holders_branch(self):
        self.fx.set("01", "in-progress", "feat-a")
        before = self.fx.read(T1)
        r = self.fx.set("01", "in-progress", "feat-b")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("feat-a", r.stdout + r.stderr)
        self.assertEqual(self.fx.read(T1), before)

    def test_manual_run_can_set_any_status(self):
        expected = [
            (("built", "feat-a"), "**Status:** `🔵` built, not verified (branch `feat-a`)"),
            (("verified", None), "**Status:** `✅` verified (branch `feat-a`)"),
            (("ready", None), "**Status:** `⬜` ready"),
            (("🟡", "feat-c"), "**Status:** `🟡` in progress (branch `feat-c`)"),
            (("✅", None), "**Status:** `✅` verified (branch `feat-c`)"),
        ]
        for (status, branch), line in expected:
            r = self.fx.set("02", status, branch)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(self.fx.status_line(T2), line)
        # a manual fix can take over a stale claim
        self.fx.set("01", "in-progress", "crashed")
        r = self.fx.set("01", "in-progress", "rescue", "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.fx.status_line(T1), "**Status:** `🟡` in progress (branch `rescue`)")


class OneRowWithoutATask(unittest.TestCase):
    """D64: tweak sets one row's tag; the capability rolls up and PLAN isn't edited."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def row(self, rid, status):
        return self.fx.run("--row", rid, "--status", status)

    def test_tags_the_row_and_rolls_up_its_capability_only(self):
        others = ["PLAN.md", "phases/01-first/phase.md", "JUMPPOINT.md", T1, T2]
        before = [self.fx.read_bytes(p) for p in others]
        r = self.row("R1.1", "verified")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(), ["R1.1: `⬜` -> `✅`", "R1: `⬜` -> `🟡`"])
        self.assertEqual(self.fx.row_tag("R1.1"), "✅")
        self.assertEqual(self.fx.row_tag("R1.2"), "⬜")
        self.assertEqual(self.fx.heading_tag("R1"), "🟡")
        self.assertEqual([self.fx.read_bytes(p) for p in others], before)
        r = self.row("R1.2", "built")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.fx.row_tag("R1.2"), "🔵")
        self.assertEqual(self.fx.heading_tag("R1"), "🔵")

    def test_the_same_tag_writes_nothing_and_says_so(self):
        before = self.fx.read_bytes("REQUIREMENTS.md")
        r = self.row("R2.1", "✅")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("R2.1: already `✅`", r.stdout)
        # the heading was behind its only child, so it is rolled up
        self.assertEqual(self.fx.heading_tag("R2"), "✅")
        self.assertNotEqual(self.fx.read_bytes("REQUIREMENTS.md"), before)

    def test_a_row_that_is_retired_or_missing_is_refused_with_nothing_written(self):
        self.fx.write("REQUIREMENTS.md", REQUIREMENTS.replace(
            "| R1.2 | two |", "| R1.2 | _Retired 2026-01-01: moved to S1._ |"))
        before = self.fx.read_bytes("REQUIREMENTS.md")
        for rid in ("R1.2", "R1.9", "R9.1", "R1", "S1"):
            with self.subTest(rid=rid):
                r = self.row(rid, "verified")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("refused", r.stderr)
                self.assertEqual(self.fx.read_bytes("REQUIREMENTS.md"), before)

    def test_a_row_and_a_task_cannot_be_mixed(self):
        before = self.fx.read_bytes("REQUIREMENTS.md")
        for args in (["--row", "R1.1", "--phase", "01", "--task", "01"],
                     ["--row", "R1.1", "--branch", "x"], ["--phase", "01"], []):
            with self.subTest(args=args):
                r = self.fx.run(*args, "--status", "verified")
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(self.fx.read_bytes("REQUIREMENTS.md"), before)


class RollUp(unittest.TestCase):
    """Fixture covers: task 01 -> R1.1, N1.1; task 02 -> R1.1 (partial), R1.2."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_only_the_last_task_covering_a_row_sets_its_tag(self):
        self.fx.set("01", "in-progress", "a")
        self.assertEqual(self.fx.row_tag("N1.1"), "🟡")  # sole cover
        self.assertEqual(self.fx.row_tag("R1.1"), "⬜")  # task 02 still ready
        self.fx.set("01", "verified")
        self.assertEqual(self.fx.row_tag("N1.1"), "✅")
        self.assertEqual(self.fx.row_tag("R1.1"), "⬜")
        self.assertEqual(self.fx.heading_tag("N1"), "✅")
        self.assertEqual(self.fx.heading_tag("R1"), "⬜")
        self.fx.set("02", "in-progress", "b")
        self.assertEqual(self.fx.row_tag("R1.1"), "🟡")
        self.assertEqual(self.fx.heading_tag("R1"), "🟡")
        self.fx.set("02", "built")
        self.assertEqual(self.fx.row_tag("R1.1"), "🔵")
        self.assertEqual(self.fx.row_tag("R1.2"), "🔵")
        self.assertEqual(self.fx.heading_tag("R1"), "🔵")
        self.fx.set("02", "verified")
        self.assertEqual(self.fx.row_tag("R1.1"), "✅")
        self.assertEqual(self.fx.row_tag("R1.2"), "✅")
        self.assertEqual(self.fx.heading_tag("R1"), "✅")
        # a row no task covers stays as it is
        self.assertEqual(self.fx.row_tag("R2.1"), "✅")
        self.assertEqual(self.fx.heading_tag("R2"), "⬜")

    def phase_meta_tag(self):
        return re.search(r"status `(.)`_$", self.fx.read("phases/01-first/phase.md"), re.M).group(1)

    def test_phase_flips_only_on_the_last_verified_task_and_reports(self):
        r = self.fx.set("01", "in-progress", "a")
        self.assertEqual((self.fx.plan_tag("01"), self.phase_meta_tag()), ("🟡", "🟡"))
        r = self.fx.set("01", "verified")
        self.assertEqual((self.fx.plan_tag("01"), self.phase_meta_tag()), ("🟡", "🟡"))
        self.assertNotIn("ready to archive", r.stdout)
        r = self.fx.set("02", "built", "b")
        self.assertEqual((self.fx.plan_tag("01"), self.phase_meta_tag()), ("🔵", "🔵"))
        self.assertNotIn("ready to archive", r.stdout)
        r = self.fx.set("02", "verified")
        self.assertEqual((self.fx.plan_tag("01"), self.phase_meta_tag()), ("✅", "✅"))
        self.assertIn("phase 01 ready to archive", r.stdout.splitlines())
        self.assertEqual(self.fx.plan_tag("02"), "⬜")  # other phases untouched

    def test_jumppoint_is_byte_identical_after_every_run(self):
        before = self.fx.read_bytes("JUMPPOINT.md")
        runs = [("01", "in-progress", "a"), ("01", "in-progress", "b"),  # 2nd refused
                ("01", "built", None), ("01", "verified", None),
                ("02", "in-progress", "b"), ("02", "verified", None),  # phase done
                ("02", "ready", None), ("02", "in-progress", "c", "--force")]
        for task, status, branch, *extra in runs:
            self.fx.set(task, status, branch, *extra)
            self.assertEqual(self.fx.read_bytes("JUMPPOINT.md"), before, (task, status))


RETIRED = "| R1.3 | _Retired 2026-01-02: moved to S3._ | check | `⬜` |"


class RetiredAndUntaggedRows(unittest.TestCase):
    """A retired row keeps its last tag frozen and doesn't count in the roll-up; a
    covered row with no Status cell is named on stderr, not silently skipped."""

    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_retired_row_is_frozen_and_left_out_of_the_capability(self):
        req = self.fx.read("REQUIREMENTS.md").replace(
            "| R1.2 | two | check | `⬜` |\n", "| R1.2 | two | check | `⬜` |\n" + RETIRED + "\n")
        self.fx.write("REQUIREMENTS.md", req)
        self.fx.write(T2, make_task("02", "Two", "R1", "01"))  # bare capability: every live child
        self.fx.set("01", "verified", "a")
        self.fx.set("02", "verified", "b")
        self.assertEqual(self.fx.row_tag("R1.2"), "✅")
        self.assertIn(RETIRED, self.fx.read("REQUIREMENTS.md"))
        self.assertEqual(self.fx.heading_tag("R1"), "✅")

    def test_covered_row_without_status_cell_is_reported(self):
        req = self.fx.read("REQUIREMENTS.md").replace(
            "## Non-functional\n",
            "## Non-functional\n\n### N2: Untagged\n\n| ID | Requirement | Acceptance criterion |\n"
            "|----|-------------|----------------------|\n| N2.1 | old table | check |\n")
        self.fx.write("REQUIREMENTS.md", req)
        self.fx.write(T1, make_task("01", "One", "R1.1, N2.1"))
        r = self.fx.set("01", "verified", "a")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("N2.1 has no Status cell; not rolled up", r.stderr)


if __name__ == "__main__":
    unittest.main()
