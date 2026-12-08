"""implement-phase's git helper (phase 04 tasks 03 and 04: R7.1 subset, R7.2, R7.3;
phase 06 task 07: R7.6 JUMPPOINT on the phase branch, R7.7 and N6.4 merge modes;
phase 06 task 08: R7.8 unmerged blockers, R7.9 parallel phases, R2.9 dev-flow override;
phase 06 task 10: R22.2 the attribution check before the push),
tested at the D20 seam: run the script on the calc fixture from
tests/make-implement-phase-fixture.sh and check only the docs and branches it leaves.

Run: python3 -m unittest tests/test_phase_git.py
"""
import json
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
PR = "https://github.com/example/calc/pull/7"
# A stub `gh` on PATH: logs each call as a JSON line to $GH_LOG; `pr checks` reports
# $GH_CI (green, red, pending, or hang to never finish).
GH_STUB = """#!/usr/bin/env python3
import json, os, sys, time
with open(os.environ["GH_LOG"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
cmd = sys.argv[1:3]
if cmd == ["pr", "create"]:
    print("%s")
elif cmd == ["pr", "checks"]:
    ci = os.environ.get("GH_CI", "green")
    if ci == "hang":
        time.sleep(30)
    print({"green": "build\\tpass\\t1m\\thttps://ci.example/1",
           "red": "build\\tfail\\t1m\\thttps://ci.example/1",
           "pending": "build\\tpending\\t0\\thttps://ci.example/1"}[ci])
    sys.exit({"green": 0, "red": 1, "pending": 8}[ci])
""" % PR
SLUGS = {"01": "01-add", "02": "02-mul", "03": "03-both"}


def run(cwd, *args, env=None):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd, capture_output=True, text=True, env=env)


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


UPDATE_STATUS = os.path.join(ROOT, "skills", "update-status", "scripts", "update_status.py")


def make_two_phases(root, blocked_by="none", override=None):
    """Phase 06 task 08 fixture: phases 01-base and 02-next, one task each, both written on
    main (tagged `fixture-base`). PLAN's Blocked by for 02 is `blocked_by`. `override` is
    the text of a docs/flows/dev-develop.md, if any."""
    os.makedirs(root)
    sh = lambda *a: subprocess.run(["git", "-C", root, *a], check=True, capture_output=True)
    sh("init", "-q", "-b", "main")
    sh("config", "user.email", "fixture@example.invalid")
    sh("config", "user.name", "fixture")
    files = {
        "docs/PLAN.md": "# Plan\n\n| # | Phase | R-ids | N-ids checked here | Blocked by | Status |\n"
                        "|---|---|---|---|---|---|\n| 01 | Base | R1 | | none | `⬜` |\n"
                        f"| 02 | Next | R2 | | {blocked_by} | `⬜` |\n\n## 01: Base\n\n- **Goal:** base.\n\n"
                        "## 02: Next\n\n- **Goal:** next.\n",
        "docs/REQUIREMENTS.md": "# Requirements\n\n## In Scope\n\n### R1: Base `⬜`\n\n"
                                "| ID | Behaviour | Acceptance | Status |\n|---|---|---|---|\n"
                                "| R1.1 | base | base | `⬜` |\n\n### R2: Next `⬜`\n\n"
                                "| ID | Behaviour | Acceptance | Status |\n|---|---|---|---|\n"
                                "| R2.1 | next | next | `⬜` |\n",
        "docs/HISTORY.md": "# History\n",
    }
    for num, slug, name in (("01", "base", "Base"), ("02", "next", "Next")):
        files[f"docs/phases/{num}-{slug}/phase.md"] = (
            f"# Phase {num}: {name}\n\n_Written 2026-01-01 · closes R{int(num)} · checks none · "
            f"decisions none · blocked by: {blocked_by if num == '02' else 'none'} · status `⬜`_\n")
        files[f"docs/phases/{num}-{slug}/tasks/01-one.md"] = (
            f"# 01: One\n\n**What to build:** {slug}.\n\n**Blocked by:** None (can start immediately)\n\n"
            f"**Covers:** R{int(num)}.1\n\n**Status:** `⬜` ready\n\n- [ ] {slug} works\n")
    if override:
        files["docs/flows/dev-develop.md"] = override
    for path, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
        with open(os.path.join(root, path), "w", encoding="utf-8") as f:
            f.write(text)
    sh("add", "-A")
    sh("commit", "-qm", "fixture: two phases")
    sh("tag", "fixture-base")


def build_phase_branch(root, num, slug, status="verified", archive=False):
    """Phase `num` built on its own branch `phase/<num>-<slug>`, not merged to main."""
    branch = f"phase/{num}-{slug}"
    sh = lambda *a: subprocess.run(["git", "-C", root, *a], check=True, capture_output=True)
    sh("checkout", "-q", "-b", branch)
    with open(os.path.join(root, f"p{num}.txt"), "w") as f:
        f.write(f"phase {num} code\n")
    subprocess.run([sys.executable, UPDATE_STATUS, "--docs", "docs", "--phase", num, "--task", "01",
                    "--status", status, "--branch", branch], cwd=root, check=True, capture_output=True)
    sh("add", "-A")
    sh("commit", "-qm", f"phase {num} built")
    sh("checkout", "-q", "main")
    if archive:
        r = run(root, "archive", "--phase", num)
        assert r.returncode == 0, r.stdout + r.stderr
    return branch


class TwoPhases(unittest.TestCase):
    """Phase 06 task 08: where a phase branch starts on its first claim (R7.8, R7.9, R2.9)."""
    blocked_by = "none"
    override = None

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = os.path.join(self.tmp.name, "proj")
        make_two_phases(self.repo, self.blocked_by, self.override)

    def claim(self, phase, *extra):
        return run(self.repo, "claim", "--phase", phase, "--task", "01", *extra)


class UnmergedBlocker(TwoPhases):
    """R7.8, D42: 02 is blocked by 01, which is built on phase/01-base but not on main."""
    blocked_by = "01"

    def setUp(self):
        super().setUp()
        self.blocker = build_phase_branch(self.repo, "01", "base")

    def test_first_claim_asks_wait_or_stack_and_creates_nothing(self):
        r = self.claim("02")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("phase/01-base", r.stdout)
        self.assertRegex(r.stdout, r"(?i)wait.*stack")
        self.assertEqual(git(self.repo, "branch", "--list", "phase/02-*"), "", "no branch made before the answer")

    def test_status_names_the_question_before_any_claim(self):
        r = run(self.repo, "status", "--phase", "02")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"blocker 01 built, not on main \(phase/01-base\)")

    def test_stack_starts_the_phase_branch_from_the_blockers_branch(self):
        blocker_tip = git(self.repo, "rev-parse", self.blocker)
        r = self.claim("02", "--stack")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/02-next~1"), blocker_tip,
                         "the claim commit sits right on the blocker's tip")
        self.assertEqual(git(self.repo, "rev-parse", "main"), git(self.repo, "rev-parse", "fixture-base"))

    def test_asked_again_on_a_later_run_until_the_branch_exists(self):
        self.assertEqual(self.claim("02").returncode, 4)
        self.assertEqual(self.claim("02").returncode, 4, "asked each time, not remembered")

    def test_once_the_phase_branch_exists_no_question(self):
        self.assertEqual(self.claim("02", "--stack").returncode, 0)
        r = run(self.repo, "status", "--phase", "02")
        self.assertNotIn("blocker 01", r.stdout)


class ArchivedUnmergedBlocker(TwoPhases):
    """R7.8: an archived blocker (folder gone on its branch) is built too."""
    blocked_by = "01"

    def test_archived_blocker_asks_and_stacks(self):
        blocker = build_phase_branch(self.repo, "01", "base", archive=True)
        self.assertEqual(self.claim("02").returncode, 4)
        r = self.claim("02", "--stack")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/02-next~1"), git(self.repo, "rev-parse", blocker))


class MergedOrUnbuiltBlocker(TwoPhases):
    blocked_by = "01"

    def test_merged_blocker_branches_from_main_without_asking(self):
        blocker = build_phase_branch(self.repo, "01", "base")
        git(self.repo, "merge", "-q", "--no-ff", "-m", "merge 01", blocker)
        r = self.claim("02")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/02-next~1"), git(self.repo, "rev-parse", "main"))

    def test_blocker_in_progress_is_not_built_so_no_question(self):
        build_phase_branch(self.repo, "01", "base", status="in-progress")
        r = self.claim("02")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/02-next~1"), git(self.repo, "rev-parse", "main"))

    def test_stack_with_no_unmerged_blocker_is_refused(self):
        r = self.claim("02", "--stack")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no built, unmerged blocker", r.stdout)


class ParallelPhases(TwoPhases):
    """R7.9, D43: 01 and 02 aren't blocked by each other; each branches from main."""

    def test_two_parallel_phases_each_branch_from_main(self):
        main = git(self.repo, "rev-parse", "main")
        self.assertEqual(self.claim("01").returncode, 0)
        wt = os.path.join(self.repo, ".worktrees", "01-base-t01")
        with open(os.path.join(wt, "p01.txt"), "w") as f:
            f.write("01 work\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-qm", "01 work")
        r = self.claim("02")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/01-base~1"), main)
        self.assertEqual(git(self.repo, "rev-parse", "phase/02-next~1"), main)
        self.assertNotIn("p01.txt", git(self.repo, "ls-tree", "--name-only", "phase/02-next"))

    def test_built_unmerged_phase_that_isnt_a_blocker_asks_nothing(self):
        build_phase_branch(self.repo, "01", "base")
        r = self.claim("02")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/02-next~1"), git(self.repo, "rev-parse", "main"))


class DevFlowOverride(TwoPhases):
    """R2.9, D39: an override that starts phase branches from `develop`; the skill passes
    it as `claim --base develop`, and status names the override file to read."""
    override = ("# F1: Dev flow (develop)\n\n1. **Phase branch.** The first claim of a phase makes "
                "`phase/NN-slug` from `develop`, not main.\n")

    def setUp(self):
        super().setUp()
        git(self.repo, "branch", "develop")
        git(self.repo, "checkout", "-q", "develop")
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "develop only")
        git(self.repo, "checkout", "-q", "main")

    def test_status_names_the_override_file(self):
        r = run(self.repo, "status", "--phase", "01")
        self.assertIn("dev flow override: docs/flows/dev-develop.md", r.stdout)

    def test_base_starts_the_phase_branch_from_the_named_branch(self):
        r = self.claim("01", "--base", "develop")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(self.repo, "rev-parse", "phase/01-base~1"), git(self.repo, "rev-parse", "develop"))

    def test_unknown_base_is_an_error(self):
        r = self.claim("01", "--base", "nope")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(git(self.repo, "branch", "--list", "phase/01-*"), "")


class FinishedPhase(Base):
    """Phase 06 task 07: the finished-phase fixture (every task ✅ on phase/01-calc),
    archived, with a bare local remote as origin."""
    extra = ("--finished",)

    def setUp(self):
        super().setUp()
        self.remote = os.path.join(self.tmp.name, "remote.git")
        subprocess.run(["git", "init", "-q", "--bare", self.remote], check=True)
        git(self.repo, "remote", "add", "origin", self.remote)
        git(self.repo, "push", "-q", "origin", "main")
        r = run(self.repo, "archive", "--phase", "01")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def write_jumppoint(self, text="# Calc: Jumppoint\n\nNext: grill-requirements\n"):
        """What the update-jumppoint subagent does: write JUMPPOINT in the worktree it's given."""
        r = run(self.repo, "jumppoint", "--phase", "01")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        wt = re.search(r"worktree (\S+)", r.stdout).group(1)
        with open(os.path.join(wt, "docs", "JUMPPOINT.md"), "w", encoding="utf-8") as f:
            f.write(text)
        return wt


class JumppointOnPhaseBranch(FinishedPhase):
    """R7.6, D30: JUMPPOINT is committed on the phase branch, never on the default branch."""

    def test_jumppoint_is_in_the_phase_branch_diff_and_merges_clean(self):
        wt = self.write_jumppoint()
        r = run(self.repo, "land", "--phase", "01", "--jumppoint")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(wt))
        self.assertIn("docs/JUMPPOINT.md", git(self.repo, "diff", "--name-only", f"main..{INT}").split())
        self.assertEqual(git(self.repo, "rev-parse", "main"), git(self.repo, "rev-parse", "fixture-base^{commit}"),
                         "nothing committed on the default branch")
        self.assertEqual(git(self.repo, "log", "-1", "--format=%s", INT), "jumppoint: phase 01 next step")
        # Merging the phase branch leaves no JUMPPOINT change behind.
        git(self.repo, "merge", "-q", "--no-ff", "-m", "merge phase", INT)
        self.assertEqual(git(self.repo, "diff", "--name-only", INT, "main"), "")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")

    def test_jumppoint_worktree_sees_the_archived_tip(self):
        wt = self.write_jumppoint()
        self.assertFalse(os.path.exists(os.path.join(wt, "docs", "phases", "01-calc")))
        with open(os.path.join(wt, "docs", "HISTORY.md"), encoding="utf-8") as f:
            self.assertIn("Phase 01 Calc archived", f.read())

    def test_unchanged_jumppoint_is_refused(self):
        run(self.repo, "jumppoint", "--phase", "01")
        r = run(self.repo, "land", "--phase", "01", "--jumppoint")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("JUMPPOINT", r.stdout)

    def test_other_changes_in_the_jumppoint_worktree_are_refused(self):
        wt = self.write_jumppoint()
        with open(os.path.join(wt, "docs", "PLAN.md"), "a") as f:
            f.write("stray\n")
        before = git(self.repo, "rev-parse", INT)
        r = run(self.repo, "land", "--phase", "01", "--jumppoint")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("docs/PLAN.md", r.stdout)
        self.assertEqual(git(self.repo, "rev-parse", INT), before)


class Handover(FinishedPhase):
    """The finished, archived phase with JUMPPOINT committed, a stub `gh` on PATH and
    helpers to record merge-mode decisions and read what reached the remote."""

    def setUp(self):
        super().setUp()
        self.write_jumppoint()
        r = run(self.repo, "land", "--phase", "01", "--jumppoint")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        bindir = os.path.join(self.tmp.name, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "gh"), "w") as f:
            f.write(GH_STUB)
        os.chmod(os.path.join(bindir, "gh"), 0o755)
        self.log = os.path.join(self.tmp.name, "gh.log")
        self.env = dict(os.environ, PATH=bindir + os.pathsep + os.environ["PATH"], GH_LOG=self.log)

    def decide(self, *modes):
        """Record merge-mode decisions in REQUIREMENTS on the phase branch, in order."""
        self.append_requirements(*(f"- **D{i}:** Merge mode: {mode}" for i, mode in enumerate(modes, 1)))

    def append_requirements(self, *lines):
        """Append lines under a Decisions heading in REQUIREMENTS on the phase branch."""
        wt = os.path.join(self.tmp.name, "decide")
        git(self.repo, "worktree", "add", "-q", "--detach", wt, INT)
        with open(os.path.join(wt, "docs", "REQUIREMENTS.md"), "a", encoding="utf-8") as f:
            f.write("\n## Decisions\n\n")
            for line in lines:
                f.write(line + "\n")
        git(wt, "commit", "-qam", "decide merge mode")
        git(self.repo, "update-ref", f"refs/heads/{INT}", git(wt, "rev-parse", "HEAD"))
        git(self.repo, "worktree", "remove", "--force", wt)

    def handover(self, ci="green", *extra):
        return run(self.repo, "handover", "--phase", "01", *extra, env=dict(self.env, GH_CI=ci))

    def gh_calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [json.loads(l)[:2] for l in f if l.strip()]

    def pushed(self):
        return git(self.remote, "rev-parse", "--verify", "-q", f"refs/heads/{INT}")

    def assert_main_unmoved(self):
        self.assertEqual(git(self.remote, "rev-parse", "main"), git(self.repo, "rev-parse", "fixture-base^{commit}"))
        self.assertEqual(git(self.repo, "rev-parse", "main"), git(self.repo, "rev-parse", "fixture-base^{commit}"))



class MergeModes(Handover):
    """R7.7, D24, D41, D49, N6.4: `handover` acts on the project's merge mode, read from
    REQUIREMENTS on the phase branch (last `Merge mode:` line wins; none means by hand)."""

    def test_no_decision_is_by_hand_and_pushes_nothing(self):
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("merge mode: by hand", r.stdout)
        self.assertIn("nothing pushed", r.stdout)
        self.assertEqual(self.pushed(), "")
        self.assertEqual(self.gh_calls(), [])
        self.assert_main_unmoved()

    def test_by_hand_pushes_nothing(self):
        self.decide("by hand")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("nothing pushed", r.stdout)
        self.assertEqual(self.pushed(), "")
        self.assertEqual(self.gh_calls(), [])

    def test_push_and_pr_pushes_and_opens_a_pr_only(self):
        self.decide("push + PR")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.pushed(), git(self.repo, "rev-parse", INT))
        self.assertEqual(self.gh_calls(), [["pr", "create"]])
        with open(self.log) as f:
            create = json.loads(f.readline())
        self.assertIn("--base", create)
        self.assertEqual(create[create.index("--base") + 1], "main")
        self.assertEqual(create[create.index("--head") + 1], INT)
        self.assertIn(PR, r.stdout)
        self.assert_main_unmoved()

    def test_pr_title_comes_from_the_phase_slug_not_the_archive_commit_message(self):
        self.decide("push + PR")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(self.log) as f:
            create = json.loads(f.readline())
        self.assertEqual(create[create.index("--title") + 1], "Phase 01: Calc")

    def test_last_merge_mode_line_wins(self):
        self.decide("push + watch CI + merge", "push + PR")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.gh_calls(), [["pr", "create"]])

    def test_auto_merges_on_green(self):
        self.decide("push + watch CI + merge")
        r = self.handover("green")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.pushed(), git(self.repo, "rev-parse", INT))
        self.assertEqual(self.gh_calls(), [["pr", "create"], ["pr", "checks"], ["pr", "merge"]])
        self.assertIn("merged", r.stdout)

    def test_auto_stops_on_red_with_the_failure_and_no_fix(self):
        self.decide("push + watch CI + merge")
        before = git(self.repo, "rev-parse", INT)
        r = self.handover("red")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertEqual(self.gh_calls(), [["pr", "create"], ["pr", "checks"]], "no merge")
        self.assertIn("build\tfail", r.stdout, "the failure is shown")
        self.assertIn("no fix attempted", r.stdout)
        self.assertEqual(git(self.repo, "rev-parse", INT), before, "nothing committed to fix it")
        self.assertEqual(self.pushed(), before)
        self.assert_main_unmoved()

    def test_auto_stops_on_pending(self):
        self.decide("push + watch CI + merge")
        r = self.handover("pending")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertEqual(self.gh_calls(), [["pr", "create"], ["pr", "checks"]], "no merge")
        self.assertIn("pending", r.stdout)
        self.assert_main_unmoved()

    def test_auto_stops_when_ci_never_finishes(self):
        self.decide("push + watch CI + merge")
        r = self.handover("hang", "--ci-timeout", "1")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertEqual(self.gh_calls(), [["pr", "create"], ["pr", "checks"]], "no merge")
        self.assertIn("pending", r.stdout)

    def test_a_malformed_merge_mode_line_is_named_and_ignored(self):
        self.decide("push+PR")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("push+PR", r.stdout)
        self.assertIn("merge mode: by hand", r.stdout)
        self.assertEqual(self.pushed(), "")


    def test_prose_naming_merge_mode_is_not_a_decision(self):
        """Only a D-id decision line counts: prose such as D49's own wording, a table row or a
        bullet that only mentions `Merge mode:` is neither read nor reported as malformed."""
        self.append_requirements(
            "- **D49:** The merge-mode decision line reads `Merge mode: ` then exactly `by hand`, "
            "`push + PR` or `push + watch CI + merge`; the last match wins.",
            "| R3.5 | records Merge mode: push + PR as a D-id | ok | `✅` |",
            "Merge mode: push + PR",
            "- **D50:** Merge mode: by hand")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("ignored", r.stdout)
        self.assertIn("merge mode: by hand", r.stdout)
        self.assertEqual(self.gh_calls(), [])


class AttributionBeforePush(Handover):
    """R22.2, D45, D46, N6.5: in the push modes handover runs the attribution check on the
    phase branch before `git push`; by hand it names the command for the user to run."""

    TRAILER = "Co-Authored-By: Claude <noreply@anthropic.com>"

    def flagged_commit(self, subject="tweak add"):
        """One unpushed commit on the phase branch carrying a Claude trailer."""
        wt = os.path.join(self.tmp.name, "flag")
        git(self.repo, "worktree", "add", "-q", "--detach", wt, INT)
        with open(os.path.join(wt, "flag.txt"), "a") as f:
            f.write(subject + "\n")
        git(wt, "add", "flag.txt")
        git(wt, "commit", "-qm", f"{subject}\n\n{self.TRAILER}")
        git(self.repo, "update-ref", f"refs/heads/{INT}", git(wt, "rev-parse", "HEAD"))
        git(self.repo, "worktree", "remove", "--force", wt)
        return git(self.repo, "rev-parse", INT)

    def remote_messages(self):
        return git(self.remote, "log", "--format=%an <%ae>%n%B", f"refs/heads/{INT}")

    def test_push_mode_cleans_the_flagged_commit_before_pushing(self):
        self.decide("push + PR")
        flagged = self.flagged_commit()
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"cleaned {flagged}", r.stdout)
        self.assertLess(r.stdout.index("cleaned"), r.stdout.index("pushed phase/"), "check runs before the push")
        self.assertNotIn("Co-Authored-By", self.remote_messages())
        self.assertEqual(self.pushed(), git(self.repo, "rev-parse", INT))
        self.assertNotEqual(self.pushed(), flagged)
        self.assertEqual(git(self.repo, "log", "-1", "--format=%s", INT), "tweak add")

    def test_auto_mode_cleans_too(self):
        self.decide("push + watch CI + merge")
        self.flagged_commit()
        r = self.handover("green")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("cleaned", r.stdout)
        self.assertNotIn("Co-Authored-By", self.remote_messages())

    def test_clean_branch_reports_clean_and_pushes(self):
        self.decide("push + PR")
        before = git(self.repo, "rev-parse", INT)
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("attribution: clean", r.stdout)
        self.assertEqual(self.pushed(), before, "a clean branch is pushed unchanged")

    def test_pushed_flagged_commits_are_listed_and_the_push_goes_on(self):
        """N6.5: commits already on the remote are only listed; blocking would not remove
        them, so the push of the (clean) new commits goes ahead."""
        self.decide("push + PR")
        flagged = self.flagged_commit()
        git(self.repo, "push", "-q", "origin", INT)
        self.flagged_commit("tweak again")
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"pushed {flagged}", r.stdout)
        self.assertIn("already on the remote", r.stdout)
        self.assertIn("cleaned", r.stdout)
        self.assertEqual(self.pushed(), git(self.repo, "rev-parse", INT))
        self.assertEqual(git(self.remote, "log", "-1", "--format=%B", INT).strip(), "tweak again")
        self.assertEqual(self.gh_calls(), [["pr", "create"]])

    def test_a_failed_check_stops_before_the_push(self):
        self.decide("push + PR")
        flagged = self.flagged_commit()
        git(self.repo, "config", "--unset", "user.name")
        git(self.repo, "config", "--unset", "user.email")
        env = dict(self.env, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        r = run(self.repo, "handover", "--phase", "01", env=env)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("attribution", r.stderr)
        self.assertEqual(self.pushed(), "", "nothing pushed")
        self.assertEqual(self.gh_calls(), [])
        self.assertEqual(git(self.repo, "rev-parse", INT), flagged)

    def test_by_hand_names_the_check_command_and_runs_nothing(self):
        self.decide("by hand")
        flagged = self.flagged_commit()
        r = self.handover()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"check_attribution\.py --branch phase/01-calc --base main")
        self.assertEqual(git(self.repo, "rev-parse", INT), flagged, "by hand rewrites nothing")
        self.assertEqual(self.pushed(), "")

    def test_no_git_hook_is_installed(self):
        """D45: the check is a script, never a git hook."""
        self.decide("push + PR")
        self.flagged_commit()
        self.handover()
        hooks = os.path.join(self.repo, ".git", "hooks")
        self.assertEqual([h for h in os.listdir(hooks) if not h.endswith(".sample")], [])
        self.assertEqual(git(self.repo, "config", "--get", "core.hooksPath"), "")


class HandoverGuards(FinishedPhase):
    """handover comes last: after the archive and the JUMPPOINT commit (R7.6)."""

    def test_refused_before_jumppoint_is_committed(self):
        r = run(self.repo, "handover", "--phase", "01")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("JUMPPOINT", r.stdout)

    def test_refused_before_archive(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = os.path.join(tmp.name, "calc")
        subprocess.run(["bash", MAKE, repo, "--finished"], check=True, capture_output=True)
        r = run(repo, "handover", "--phase", "01")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("not archived", r.stdout)


if __name__ == "__main__":
    unittest.main()
