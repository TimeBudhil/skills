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
    text = open(TASK_TEMPLATE, encoding="utf-8").read()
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


if __name__ == "__main__":
    unittest.main()
