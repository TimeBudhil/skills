"""implement-phase's git helper (phase 04 tasks 03 and 04: R7.1 subset, R7.2, R7.3),
tested at the D20 seam: run the script on the calc fixture from
tests/make-implement-phase-fixture.sh and check only the docs and branches it leaves.

Run: python3 -m unittest tests/test_phase_git.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "implement-phase", "scripts", "phase_git.py")
MAKE = os.path.join(ROOT, "tests", "make-implement-phase-fixture.sh")
INT = "phase/01-calc"
SLUGS = {"01": "01-add", "02": "02-mul", "03": "03-both"}


def run(cwd, *args):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd, capture_output=True, text=True)


def git(cwd, *args, env=None):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True,
                          env=env).stdout.strip()


def status_at(repo, rev, task):
    text = git(repo, "show", f"{rev}:docs/phases/01-calc/tasks/{SLUGS[task]}.md")
    return re.search(r"^\*\*Status:\*\* (.*)$", text, re.M).group(1)


class Base(unittest.TestCase):
    extra = ()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = os.path.join(self.tmp.name, "calc")
        subprocess.run(["bash", MAKE, self.repo, *self.extra], check=True, capture_output=True)

    def tearDown(self):
        self.tmp.cleanup()

    def claim(self, task):
        r = run(self.repo, "claim", "--phase", "01", "--task", task)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return re.search(r"worktree (\S+)", r.stdout).group(1)

    def build(self, wt, task, text, tick=True):
        """What an implementer does: commit work, tick its checklist."""
        with open(os.path.join(wt, f"t{task}.txt"), "w") as f:
            f.write(text)
        path = os.path.join(wt, "docs/phases/01-calc/tasks", SLUGS[task] + ".md")
        if tick:
            with open(path, encoding="utf-8") as f:
                body = f.read().replace("- [ ]", "- [x]")
            with open(path, "w", encoding="utf-8") as f:
                f.write(body)
        git(wt, "add", "-A")
        git(wt, "commit", "-qm", f"task {task}")


class Status(Base):
    def test_whole_phase_frontier(self):
        r = run(self.repo, "status", "--phase", "01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("01 frontier", r.stdout)
        self.assertIn("02 frontier", r.stdout)
        self.assertRegex(r.stdout, r"03 waiting on 01 `⬜`, 02 `⬜`")

    def test_subset_lists_only_named_tasks(self):
        r = run(self.repo, "status", "--phase", "01", "--tasks", "02,03")
        self.assertNotRegex(r.stdout, r"(?m)^01 ")
        self.assertRegex(r.stdout, r"(?m)^02 frontier")
        self.assertRegex(r.stdout, r"(?m)^03 waiting on 01")

    def test_unknown_task_in_subset_is_an_error(self):
        r = run(self.repo, "status", "--phase", "01", "--tasks", "02,09")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("09", r.stdout + r.stderr)


class Claim(Base):
    def test_claim_commits_on_integration_and_opens_worktree(self):
        wt = self.claim("02")
        self.assertEqual(git(self.repo, "rev-parse", "main"), git(self.repo, "rev-parse", "fixture-base"))
        self.assertEqual(status_at(self.repo, INT, "02"), "`🟡` in progress (branch `phase/01-calc-t02`)")
        self.assertEqual(git(self.repo, "log", "-1", "--format=%s", INT), "claim: phase 01 task 02")
        self.assertEqual(git(wt, "branch", "--show-current"), "phase/01-calc-t02")
        self.assertEqual(git(wt, "rev-parse", "HEAD"), git(self.repo, "rev-parse", INT))
        self.assertEqual(git(self.repo, "status", "--porcelain"), "", "main checkout stays clean")

    def test_claimed_task_is_skipped_with_its_branch(self):
        self.claim("02")
        r = run(self.repo, "claim", "--phase", "01", "--task", "02")
        self.assertEqual(r.returncode, 2)
        self.assertIn("phase/01-calc-t02", r.stdout)
        self.assertTrue(status_at(self.repo, INT, "01").startswith("`⬜`"), "an unbuilt claim is released")
        r = run(self.repo, "status", "--phase", "01")
        self.assertRegex(r.stdout, r"02 claimed by phase/01-calc-t02 \(live")

    def test_blocked_task_is_refused(self):
        r = run(self.repo, "claim", "--phase", "01", "--task", "03")
        self.assertEqual(r.returncode, 2)
        self.assertIn("waiting on", r.stdout)

    def test_parallel_claims_of_one_task_have_one_winner(self):
        with ThreadPoolExecutor(6) as ex:
            rs = list(ex.map(lambda _: run(self.repo, "claim", "--phase", "01", "--task", "01"), range(6)))
        self.assertEqual(sorted(r.returncode for r in rs), [0, 2, 2, 2, 2, 2],
                         [r.stdout + r.stderr for r in rs])
        claims = git(self.repo, "log", "--format=%s", f"fixture-base..{INT}").splitlines()
        self.assertEqual(claims, ["claim: phase 01 task 01"])

    def test_parallel_claims_of_different_tasks_all_land(self):
        with ThreadPoolExecutor(2) as ex:
            rs = list(ex.map(lambda t: run(self.repo, "claim", "--phase", "01", "--task", t), ["01", "02"]))
        self.assertEqual([r.returncode for r in rs], [0, 0], [r.stdout + r.stderr for r in rs])
        self.assertTrue(status_at(self.repo, INT, "01").startswith("`🟡`"))
        self.assertTrue(status_at(self.repo, INT, "02").startswith("`🟡`"))


class StaleGone(Base):
    extra = ("--stale", "01")

    def test_gone_branch_is_reported_never_taken(self):
        r = run(self.repo, "status", "--phase", "01")
        self.assertRegex(r.stdout, r"01 claimed by phase/01-calc-t01 \(stale: branch gone\)")
        r = run(self.repo, "claim", "--phase", "01", "--task", "01")
        self.assertEqual(r.returncode, 2)
        self.assertIn("stale", r.stdout)
        self.assertEqual(git(self.repo, "log", "--format=%s", f"fixture-base..{INT}"), "", "nothing claimed")
        self.assertEqual(git(self.repo, "branch", "--list", "phase/01-calc-t01"), "", "not taken over")


class StaleIdle(Base):
    def test_idle_branch_is_reported_stale(self):
        wt = self.claim("01")
        env = dict(os.environ, GIT_AUTHOR_DATE="2000-01-01T00:00:00", GIT_COMMITTER_DATE="2000-01-01T00:00:00")
        subprocess.run(["git", "-C", wt, "commit", "-q", "--allow-empty", "-m", "old"], env=env, check=True)
        r = run(self.repo, "status", "--phase", "01", "--idle-hours", "24")
        self.assertRegex(r.stdout, r"01 claimed by phase/01-calc-t01 \(stale: idle \d+h\)")


class Land(Base):
    def test_land_merges_sets_verified_and_cleans_up(self):
        wt = self.claim("01")
        self.build(wt, "01", "add")
        r = run(self.repo, "land", "--phase", "01", "--task", "01")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("task 01/01: `🟡` -> `✅`", r.stdout)
        self.assertEqual(status_at(self.repo, INT, "01"), f"`✅` verified (branch `{INT}`)")
        self.assertEqual(git(self.repo, "show", f"{INT}:t01.txt"), "add")
        self.assertFalse(os.path.exists(wt))
        self.assertEqual(git(self.repo, "branch", "--list", "phase/01-calc-t01"), "")

    def test_unticked_checklist_lands_as_built(self):
        wt = self.claim("01")
        self.build(wt, "01", "add", tick=False)
        r = run(self.repo, "land", "--phase", "01", "--task", "01")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(status_at(self.repo, INT, "01").startswith("`🔵`"))

    def test_two_branches_land_and_open_the_blocked_task(self):
        w1, w2 = self.claim("01"), self.claim("02")
        self.build(w1, "01", "add")
        self.build(w2, "02", "mul")
        for t in ("02", "01"):
            r = run(self.repo, "land", "--phase", "01", "--task", t)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(run(self.repo, "status", "--phase", "01").stdout, r"03 frontier")

    def test_conflict_is_refused_until_the_branch_merges_the_tip(self):
        w1, w2 = self.claim("01"), self.claim("02")
        for wt, t in ((w1, "01"), (w2, "02")):
            with open(os.path.join(wt, "calc.py"), "a") as f:
                f.write(f"# {t}\n")
            self.build(wt, t, t)
        self.assertEqual(run(self.repo, "land", "--phase", "01", "--task", "01").returncode, 0)
        r = run(self.repo, "land", "--phase", "01", "--task", "02")
        self.assertEqual(r.returncode, 3)
        self.assertIn(f"merge {INT}", r.stdout)
        self.assertTrue(status_at(self.repo, INT, "02").startswith("`🟡`"))
        self.assertTrue(os.path.exists(w2), "the conflicting worktree is kept for the merger")

    def test_dirty_worktree_is_refused(self):
        wt = self.claim("01")
        with open(os.path.join(wt, "wip.txt"), "w") as f:
            f.write("x")
        r = run(self.repo, "land", "--phase", "01", "--task", "01")
        self.assertEqual(r.returncode, 3)
        self.assertIn("uncommitted", r.stdout)


class Cleanup(Base):
    def test_cleanup_removes_landed_and_keeps_unmerged_work(self):
        w1, w2 = self.claim("01"), self.claim("02")
        self.build(w2, "02", "mul")
        r = run(self.repo, "cleanup", "--phase", "01", "--tasks", "01,02")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(w1), "a worktree with no work of its own is removed")
        self.assertTrue(os.path.exists(w2), "unmerged work is kept")
        self.assertIn("kept", r.stdout)
        self.assertIn("phase/01-calc-t02", r.stdout)
        self.assertTrue(status_at(self.repo, INT, "01").startswith("`⬜`"), "an unbuilt claim is released")

    def test_cleanup_never_touches_another_windows_claim(self):
        mine, theirs = self.claim("01"), self.claim("02")  # 02: a fresh claim, no commits yet
        r = run(self.repo, "cleanup", "--phase", "01", "--tasks", "01")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(mine))
        self.assertTrue(os.path.exists(theirs), "another window's worktree is left alone")
        self.assertEqual(status_at(self.repo, INT, "02"), "`🟡` in progress (branch `phase/01-calc-t02`)")
        self.assertNotEqual(git(self.repo, "branch", "--list", "phase/01-calc-t02"), "")

    def test_cleanup_needs_the_runs_tasks(self):
        self.claim("01")
        self.assertNotEqual(run(self.repo, "cleanup", "--phase", "01").returncode, 0)


class Archive(Base):
    """Phase 04 task 06 (R7.5, N6.1): the CONVENTIONS archive rule, run by the script."""

    def finish_phase(self):
        for group in (("01", "02"), ("03",)):
            for t in group:
                self.build(self.claim(t), t, t)
            for t in group:
                r = run(self.repo, "land", "--phase", "01", "--task", t)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("phase 01 ready to archive", r.stdout)

    def archive(self):
        return run(self.repo, "archive", "--phase", "01", "--choices", "add and mul share one parser")

    def test_archive_writes_history_then_deletes_the_folder_in_one_commit(self):
        self.finish_phase()
        r = self.archive()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        history = git(self.repo, "show", f"{INT}:docs/HISTORY.md")
        self.assertRegex(history, r"(?m)^## \d{4}-\d\d-\d\d: Phase 01 Calc archived \(R1\)$")
        self.assertIn("- **R-ids closed:** R1", history)
        self.assertIn("- **Decisions:** none", history)
        self.assertIn("- **Notable choices:** add and mul share one parser", history)
        self.assertIn(f"- **Branch:** {INT}", history)
        self.assertEqual(git(self.repo, "ls-tree", "--name-only", INT, "docs/phases/"), "")
        files = git(self.repo, "diff-tree", "--no-commit-id", "--name-only", "-r", INT).split()
        self.assertIn("docs/HISTORY.md", files)
        self.assertIn("docs/phases/01-calc/phase.md", files, "the folder goes in the HISTORY commit")
        plan = git(self.repo, "show", f"{INT}:docs/PLAN.md")
        self.assertNotIn("## 01:", plan)
        self.assertEqual([l for l in plan.splitlines() if "Calc" in l],
                         ["| 01 | Calc | R1 | | none | `✅` |"], "PLAN shows the phase on one line")
        self.assertEqual(git(self.repo, "rev-parse", "main"), git(self.repo, "rev-parse", "fixture-base^{commit}"))

    def test_archive_is_refused_until_every_task_is_verified(self):
        self.build(self.claim("01"), "01", "01")
        run(self.repo, "land", "--phase", "01", "--task", "01")
        r = self.archive()
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("not ready", r.stdout)
        self.assertNotEqual(git(self.repo, "ls-tree", "--name-only", INT, "docs/phases/"), "")

    def test_a_failed_history_write_leaves_the_folder(self):
        self.finish_phase()
        # Simulated failure: HISTORY.md can't be appended to (it's a directory on the tip).
        wt = os.path.join(self.tmp.name, "break")
        git(self.repo, "worktree", "add", "-q", "--detach", wt, INT)
        git(wt, "rm", "-q", "docs/HISTORY.md")
        os.makedirs(os.path.join(wt, "docs", "HISTORY.md"))
        open(os.path.join(wt, "docs", "HISTORY.md", "x"), "w").close()
        git(wt, "add", "-A")
        git(wt, "commit", "-qm", "break HISTORY")
        git(self.repo, "update-ref", f"refs/heads/{INT}", git(wt, "rev-parse", "HEAD"))
        git(self.repo, "worktree", "remove", "--force", wt)
        before = git(self.repo, "rev-parse", INT)
        r = self.archive()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("folder stays", r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", INT), before, "nothing is published")
        self.assertIn("01-calc", git(self.repo, "ls-tree", "--name-only", INT, "docs/phases/"))


class Fixes(Base):
    """Phase 04 task 06 (R7.3 review): review fixes go through their own branch, not by hand."""

    def test_fix_branch_opens_and_lands_without_moving_status(self):
        r = run(self.repo, "fix", "--phase", "01")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        wt = re.search(r"worktree (\S+)", r.stdout).group(1)
        self.assertIn(f"branch {INT}-fixes", r.stdout)
        self.assertEqual(git(wt, "branch", "--show-current"), f"{INT}-fixes")
        with open(os.path.join(wt, "fix.txt"), "w") as f:
            f.write("fixed")
        git(wt, "add", "-A")
        git(wt, "commit", "-qm", "fix: review finding")
        self.assertRegex(run(self.repo, "status", "--phase", "01").stdout, r"01 frontier")
        r = run(self.repo, "land", "--phase", "01", "--fixes")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "show", f"{INT}:fix.txt"), "fixed")
        self.assertTrue(status_at(self.repo, INT, "01").startswith("`⬜`"))
        self.assertFalse(os.path.exists(wt))
        self.assertEqual(git(self.repo, "branch", "--list", f"{INT}-fixes"), "")


if __name__ == "__main__":
    unittest.main()
