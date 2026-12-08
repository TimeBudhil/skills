#!/usr/bin/env python3
"""phase_git: implement-phase's branch, claim and worktree moves. Stdlib only.

Every change to the integration branch (`phase/NN-slug`) is made in a throwaway
detached worktree and published with a compare-and-swap `git update-ref`, so
several windows on one repo can claim and land at once without a checkout of
the integration branch and without two of them taking the same task.

  status  --phase NN [--tasks 02,04] [--idle-hours H]   the graph at the integration tip
  claim   --phase NN --task NN [--stack] [--base REF]   claim a frontier task, open its worktree
  land    --phase NN --task NN                          merge its branch, set 🔵/✅, remove worktree
  cleanup --phase NN --tasks 01,02                      remove this run's leftover worktrees
  fix     --phase NN                                    open the review-fixes worktree
  land    --phase NN --fixes                            merge the review fixes, remove worktree
  archive --phase NN [--choices TEXT ...]               HISTORY entry, then delete the folder (one commit)
  jumppoint --phase NN                                  open a worktree at the tip for update-jumppoint
  land    --phase NN --jumppoint                        commit its JUMPPOINT on the phase branch, remove worktree
  handover --phase NN [--ci-timeout S]                  act on the merge mode: by hand, push + PR, or
                                                        push + watch CI + merge (only on green); the
                                                        push modes run check_attribution.py first

The first claim of a phase makes `phase/NN-slug` from the default branch, or from `--base REF`
when the project's `docs/flows/dev-*.md` override names another base (D39). Phases PLAN doesn't
mark as blocking each other each branch from it (D43). When a phase PLAN names in Blocked by is
built on its own phase branch but not on that base, the first claim stops with exit 4 and asks:
wait, or rerun with `--stack` to branch from the blocker's phase branch (D42).

Exit codes: 0 done; 1 error; 2 claim refused; 3 land refused (fix and retry), or handover
stopped (not archived, no JUMPPOINT commit, or CI red or pending: no merge); 4 claim needs the
user's answer (a blocker is built but unmerged: wait, or claim again with --stack).
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

# Cross-skill dependency, the same way in every pack script that needs it: update-status
# owns the status words and tags, the roll-up rule and the doc read/write helpers, so
# this script imports them from that skill's script instead of copying them.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "update-status", "scripts"))
import update_status  # noqa: E402  (update-status owns the status rules)

HERE = os.path.dirname(os.path.abspath(__file__))
UPDATE_STATUS = os.path.abspath(update_status.__file__)
STATUS_RE = re.compile(r"^\*\*Status:\*\* `(?P<tag>.)`[^\n]*?(?: \(branch `(?P<branch>[^`]*)`\))?[ \t]*$", re.M)
BLOCKED_RE = re.compile(r"^\*\*Blocked by:\*\* (.*)$", re.M)
TASK_FILE_RE = re.compile(r"^docs/phases/(\d\d)-[^/]+/tasks/(\d\d)-[^/]+\.md$")
WORKTREES = ".worktrees"


class Refused(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def git(*args, cwd=None, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def out(*args, cwd=None):
    return git(*args, cwd=cwd).stdout.strip()


def rev(ref, cwd=None):
    r = git("rev-parse", "--verify", "-q", ref + "^{commit}", cwd=cwd, check=False)
    return r.stdout.strip() or None


def toplevel():
    """The main checkout's root, even when run from inside a worktree."""
    common = out("rev-parse", "--path-format=absolute", "--git-common-dir")
    return os.path.dirname(common)


def default_branch():
    r = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD", check=False)
    if r.returncode == 0:
        return r.stdout.strip().split("/", 1)[1]
    return "main" if rev("refs/heads/main") else "master"


# ---- the phase graph, read from a commit ----------------------------------------

class Phase:
    def __init__(self, num):
        self.num = num.zfill(2)
        found = self.find_integration()
        start = found or default_branch()
        dirs = [l for l in out("ls-tree", "-d", "--name-only", start, "docs/phases/").splitlines()
                if os.path.basename(l).startswith(self.num + "-")]
        if not dirs and found:  # archived: the folder is gone, the branch still names it
            dirs = [f"docs/phases/{found.split('/', 1)[1]}"]
        if len(dirs) != 1:
            raise RuntimeError(f"expected one docs/phases/{self.num}-* folder on {start}, found {len(dirs)}")
        self.folder = dirs[0]
        self.slug = os.path.basename(self.folder)
        self.integration = f"phase/{self.slug}"

    def find_integration(self):
        refs = out("for-each-ref", "--format=%(refname:short)", f"refs/heads/phase/{self.num}-*").split()
        refs = [r for r in refs if not re.search(r"-(t\d\d|fixes)$", r)]
        return refs[0] if len(refs) == 1 else None

    def task_branch(self, task):
        return f"{self.integration}-t{task}"

    def title(self):
        """`Phase 01: Add Calc` from the slug `01-add-calc`; nothing is parsed from a commit."""
        return f"Phase {self.num}: {self.slug[len(self.num) + 1:].replace('-', ' ').title()}"

    def fixes_branch(self):
        return f"{self.integration}-fixes"

    def fixes_worktree(self):
        return os.path.join(toplevel(), WORKTREES, f"{self.slug}-fixes")

    def jumppoint_worktree(self):
        return os.path.join(toplevel(), WORKTREES, f"{self.slug}-jumppoint")

    def archived(self, commit):
        return not out("ls-tree", "--name-only", commit, self.folder)

    def worktree(self, task):
        return os.path.join(toplevel(), WORKTREES, f"{self.slug}-t{task}")

    def tip(self):
        return rev(f"refs/heads/{self.integration}")

    def tasks(self, commit):
        """{task: (tag, claim branch, [blockers], path)} at a commit."""
        found = {}
        for path in out("ls-tree", "-r", "--name-only", commit, f"{self.folder}/tasks/").splitlines():
            m = TASK_FILE_RE.match(path)
            if not m:
                continue
            text = out("show", f"{commit}:{path}")
            s = STATUS_RE.search(text)
            b = BLOCKED_RE.search(text)
            blockers = re.findall(r"\b\d\d\b", b.group(1)) if b else []
            found[m.group(2)] = (s["tag"] if s else "?", s["branch"] if s else None, blockers, path)
        return found


def claim_state(phase, branch, idle_hours):
    """'live' or 'stale: <why>' for a claim's branch."""
    sha = rev(f"refs/heads/{branch}") if branch else None
    if not sha:
        return "stale: branch gone"
    age = (time.time() - int(out("log", "-1", "--format=%ct", sha))) / 3600
    if age > idle_hours:
        return f"stale: idle {int(age)}h"
    return f"live, last commit {int(age * 60)}m ago" if age < 1 else f"live, last commit {int(age)}h ago"


def describe(phase, tasks, num, idle_hours):
    tag, branch, blockers, _ = tasks[num]
    if tag == "⬜":
        waiting = [b for b in blockers if b in tasks and tasks[b][0] != "✅"]
        if not waiting:
            return "frontier"
        return "waiting on " + ", ".join(f"{b} `{tasks[b][0]}`" for b in waiting)
    if tag == "🟡":
        return f"claimed by {branch} ({claim_state(phase, branch, idle_hours)})"
    return f"done `{tag}`"


def targets(tasks, arg):
    if not arg:
        return sorted(tasks)
    want = [t.strip().zfill(2) for t in arg.split(",") if t.strip()]
    unknown = [t for t in want if t not in tasks]
    if unknown:
        raise RuntimeError(f"no such task in this phase: {', '.join(unknown)}")
    return sorted(set(want))


# ---- publishing to the integration branch ---------------------------------------

def on_integration(phase, make_commits, attempts=20):
    """Run make_commits(worktree, tasks) on a detached checkout of the integration tip
    and publish the result with compare-and-swap; retry from the new tip on a race.
    make_commits returns its output lines; it may raise Refused."""
    ensure_integration(phase)
    checked_out = [l.split(" ", 1)[1] for l in out("worktree", "list", "--porcelain").splitlines()
                   if l == f"branch refs/heads/{phase.integration}"]
    if checked_out:
        raise RuntimeError(f"{phase.integration} is checked out (switch it off first)")
    for _ in range(attempts):
        tip = phase.tip()
        tmp = tempfile.mkdtemp(prefix="phase-git-")
        wt = os.path.join(tmp, "wt")
        git("worktree", "add", "-q", "--detach", wt, tip)
        try:
            lines = make_commits(wt, phase.tasks(tip))
            new = out("rev-parse", "HEAD", cwd=wt)
            if git("update-ref", f"refs/heads/{phase.integration}", new, tip, check=False).returncode == 0:
                return lines
        finally:
            git("worktree", "remove", "--force", wt, check=False)
            shutil.rmtree(tmp, ignore_errors=True)
        time.sleep(0.05)
    raise RuntimeError(f"{phase.integration} kept moving; try again")


def ensure_integration(phase, start=None):
    if not phase.tip():
        base = start or rev(default_branch())
        git("update-ref", f"refs/heads/{phase.integration}", base, "", check=False)


# ---- where a new phase branch starts (D42, D43) ----------------------------------

def plan_blockers(phase, commit):
    """The phase numbers PLAN's Blocked by column names for this phase, at a commit."""
    text = git("show", f"{commit}:docs/PLAN.md", check=False).stdout
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in text.splitlines()
            if l.lstrip().startswith("|")]
    header = next((r for r in rows if "Blocked by" in r), None)
    if not header:
        return []
    col = header.index("Blocked by")
    for r in rows:
        if r and r[0].zfill(2) == phase.num and len(r) > col:
            return [n.zfill(2) for n in re.findall(r"\b\d{1,2}\b", r[col])]
    return []


def unmerged_blockers(phase, base):
    """[(num, branch)] for each blocker in PLAN that is built (archived, or every task 🔵
    or ✅) on its own phase branch and not merged into `base`."""
    found = []
    base_sha = rev(base)
    built_tags = {update_status.STATUSES[s][0] for s in ("built", "verified")}
    for num in plan_blockers(phase, base_sha):
        refs = out("for-each-ref", "--format=%(refname:short)", f"refs/heads/phase/{num}-*").split()
        refs = [r for r in refs if not re.search(r"-(t\d\d|fixes)$", r)]
        if len(refs) != 1:
            continue
        tip = rev(f"refs/heads/{refs[0]}")
        if git("merge-base", "--is-ancestor", tip, base_sha, check=False).returncode == 0:
            continue
        blocker = Phase(num)
        tasks = blocker.tasks(tip)
        if blocker.archived(tip) or (tasks and all(v[0] in built_tags for v in tasks.values())):
            found.append((num, refs[0]))
    return found


def start_point(phase, a):
    """The commit a new phase branch starts from: --base (or the default branch), or with
    --stack the one built, unmerged blocker's branch. Raises Refused(4) to ask the user."""
    base = a.base or default_branch()
    if not rev(base):
        raise RuntimeError(f"no such base branch: {base}")
    blockers = unmerged_blockers(phase, base)
    if not a.stack:
        if blockers:
            names = ", ".join(f"{n} ({b})" for n, b in blockers)
            raise Refused(4, f"ask: blocker {names} is built but not on {base}. "
                             f"Wait (claim nothing now), or stack: claim again with --stack "
                             f"to start {phase.integration} from the blocker's branch")
        return rev(base)
    if not blockers:
        raise Refused(2, f"refused: --stack, but phase {phase.num} has no built, unmerged blocker")
    tips = [b for _, b in blockers]
    top = [b for b in tips if all(git("merge-base", "--is-ancestor", o, b, check=False).returncode == 0
                                  for o in tips)]
    if not top:
        raise Refused(2, f"refused: --stack needs one branch holding every unmerged blocker; "
                         f"{', '.join(tips)} are separate")
    return rev(f"refs/heads/{top[0]}")


def dev_flow_overrides(commit):
    """D39: the project's docs/flows/dev-*.md files, which replace the default steps they cover."""
    names = out("ls-tree", "--name-only", commit, "docs/flows/").splitlines()
    return [n for n in names if re.match(r"docs/flows/dev-[^/]+\.md$", n)]


def set_status(wt, phase, task, status, branch):
    r = subprocess.run([sys.executable, UPDATE_STATUS, "--docs", "docs", "--phase", phase.num,
                        "--task", task, "--status", status, "--branch", branch],
                       cwd=wt, capture_output=True, text=True)
    if r.returncode:
        raise Refused(2, r.stderr.strip())
    return r.stdout.strip().splitlines()


def exclude_worktrees():
    path = os.path.join(out("rev-parse", "--path-format=absolute", "--git-common-dir"), "info", "exclude")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = open(path).read().splitlines() if os.path.exists(path) else []
    if f"/{WORKTREES}/" not in lines:
        with open(path, "a") as f:
            f.write(f"\n/{WORKTREES}/\n")


# ---- commands --------------------------------------------------------------------

def cmd_status(phase, a):
    commit = phase.tip() or rev(default_branch())
    tasks = phase.tasks(commit)
    print(f"integration branch {phase.integration}" + ("" if phase.tip() else " (not created yet)"))
    for path in dev_flow_overrides(commit):
        print(f"dev flow override: {path} (follow it where it differs from CONVENTIONS § Dev flow)")
    if not phase.tip():
        base = a.base or default_branch()
        for num, b in unmerged_blockers(phase, base):
            print(f"blocker {num} built, not on {base} ({b}): the first claim asks wait or stack")
    for t in targets(tasks, a.tasks):
        print(f"{t} {describe(phase, tasks, t, a.idle_hours)}")


def cmd_claim(phase, a):
    task = a.task.zfill(2)
    branch = phase.task_branch(task)
    if not phase.tip():
        ensure_integration(phase, start_point(phase, a))
    tasks = phase.tasks(phase.tip())
    if task not in tasks:
        raise RuntimeError(f"no task {task} in phase {phase.num}")
    state = describe(phase, tasks, task, a.idle_hours)
    if state != "frontier":
        raise Refused(2, f"refused: task {task} is {state}")
    # The lock: creating the task branch succeeds for exactly one window.
    if git("update-ref", f"refs/heads/{branch}", phase.tip(), "", check=False).returncode:
        raise Refused(2, f"refused: task {task} is claimed by {branch} (its branch already exists)")
    try:
        def make(wt, tasks_now):
            state = describe(phase, tasks_now, task, a.idle_hours)
            if state != "frontier" and not state.startswith("claimed by " + branch):
                raise Refused(2, f"refused: task {task} is {state}")
            lines = set_status(wt, phase, task, "in-progress", branch)
            git("add", "docs", cwd=wt)
            git("commit", "-qm", f"claim: phase {phase.num} task {task}", cwd=wt)
            return lines
        lines = on_integration(phase, make)
    except BaseException:
        git("update-ref", "-d", f"refs/heads/{branch}", check=False)
        raise
    git("update-ref", f"refs/heads/{branch}", phase.tip())
    exclude_worktrees()
    wt = phase.worktree(task)
    git("worktree", "add", "-q", wt, branch)
    print("\n".join(lines))
    print(f"claimed {task} branch {branch} worktree {wt}")


def cmd_fix(phase, a):
    """A branch for the review fixes: the integration branch is never committed to by hand."""
    ensure_integration(phase)
    branch = phase.fixes_branch()
    if git("update-ref", f"refs/heads/{branch}", phase.tip(), "", check=False).returncode:
        raise Refused(3, f"refused: {branch} already exists; land it or delete it first")
    exclude_worktrees()
    wt = phase.fixes_worktree()
    git("worktree", "add", "-q", wt, branch)
    print(f"fixes branch {branch} worktree {wt}")


def land_fixes(phase):
    branch = phase.fixes_branch()
    wt_fix = phase.fixes_worktree()
    if not rev(f"refs/heads/{branch}"):
        raise Refused(3, f"refused: branch {branch} does not exist (run fix first)")
    if os.path.isdir(wt_fix) and out("status", "--porcelain", cwd=wt_fix):
        raise Refused(3, f"refused: {wt_fix} has uncommitted changes; commit them first")

    def make(wt, _tasks):
        r = git("merge", "--no-ff", "-q", "-m", f"merge: phase {phase.num} review fixes", branch,
                cwd=wt, check=False)
        if r.returncode:
            git("merge", "--abort", cwd=wt, check=False)
            raise Refused(3, f"refused: {branch} conflicts with the tip; merge {phase.integration} "
                             f"into it in {wt_fix}, resolve, commit, then land again")
        return []

    on_integration(phase, make)
    if os.path.isdir(wt_fix):
        git("worktree", "remove", "--force", wt_fix, check=False)
    git("branch", "-D", branch, check=False)
    print(f"landed review fixes on {phase.integration}")


def cmd_archive(phase, a):
    """CONVENTIONS § Archiving a phase: append the HISTORY entry, confirm it, then delete
    the folder and collapse PLAN in the same commit. Any failure publishes nothing."""
    def make(wt, tasks):
        open_ = [f"{t} `{v[0]}`" for t, v in sorted(tasks.items()) if v[0] != "✅"]
        if open_ or not tasks:
            raise Refused(3, f"refused: phase {phase.num} is not ready to archive: {', '.join(open_) or 'no tasks'}")
        doc = open(os.path.join(wt, phase.folder, "phase.md"), encoding="utf-8").read()
        name = re.search(r"^# Phase \d+: (.+)$", doc, re.M).group(1).strip()
        meta = lambda k: (re.search(rf"\b{k} ([^·_]+)", doc) or [None, "none"])[1].strip()
        closes = meta("closes")
        heading = f"## {datetime.date.today().isoformat()}: Phase {phase.num} {name} archived ({closes})"
        entry = (f"\n{heading}\n\n- **R-ids closed:** {closes}\n- **Decisions:** {meta('decisions')}\n"
                 f"- **Notable choices:** {'; '.join(a.choices) if a.choices else 'none'}\n"
                 f"- **Branch:** {phase.integration}\n")
        history = os.path.join(wt, "docs", "HISTORY.md")
        try:
            with open(history, "a", encoding="utf-8") as f:
                f.write(entry)
            written = heading in open(history, encoding="utf-8").read().splitlines()
        except OSError as e:
            raise Refused(3, f"refused: HISTORY write failed ({e}); the folder stays")
        if not written:
            raise Refused(3, "refused: HISTORY entry not found after writing; the folder stays")
        git("rm", "-rq", phase.folder, cwd=wt)
        plan = os.path.join(wt, "docs", "PLAN.md")
        if os.path.exists(plan):
            text = open(plan, encoding="utf-8").read()
            text = re.sub(rf"(?ms)^## {phase.num}:.*?(?=^## |\Z)", "", text).rstrip("\n") + "\n"
            with open(plan, "w", encoding="utf-8") as f:
                f.write(text)
        git("add", "-A", "docs", cwd=wt)
        git("commit", "-qm", f"archive: phase {phase.num} {name}", cwd=wt)
        return [heading, f"deleted {phase.folder}/"]

    lines = on_integration(phase, make)
    print("\n".join(lines))
    print(f"archived phase {phase.num} on {phase.integration}")


JUMPPOINT = "docs/JUMPPOINT.md"


def cmd_jumppoint(phase, a):
    """D30, R7.6: a detached worktree at the phase branch's tip (archive included), where
    the update-jumppoint subagent writes JUMPPOINT; `land --jumppoint` commits it there."""
    tip = phase.tip()
    if not tip:
        raise Refused(3, f"refused: {phase.integration} does not exist")
    wt = phase.jumppoint_worktree()
    if os.path.isdir(wt):
        raise Refused(3, f"refused: {wt} already exists; land it with `land --jumppoint` or remove it")
    exclude_worktrees()
    git("worktree", "add", "-q", "--detach", wt, tip)
    print(f"jumppoint worktree {wt} (at {phase.integration})")


def land_jumppoint(phase):
    wt_jp = phase.jumppoint_worktree()
    if not os.path.isdir(wt_jp):
        raise Refused(3, f"refused: {wt_jp} does not exist (run jumppoint first)")
    changed = [l[3:] for l in git("status", "--porcelain", "-uall", cwd=wt_jp).stdout.splitlines()]
    if JUMPPOINT not in changed:
        raise Refused(3, f"refused: {JUMPPOINT} is unchanged in {wt_jp}; run update-jumppoint there first")
    stray = [c for c in changed if c != JUMPPOINT]
    if stray:
        raise Refused(3, f"refused: {wt_jp} changed more than {JUMPPOINT}: {', '.join(stray)}")
    text = open(os.path.join(wt_jp, JUMPPOINT), encoding="utf-8").read()

    def make(wt, _tasks):
        with open(os.path.join(wt, JUMPPOINT), "w", encoding="utf-8") as f:
            f.write(text)
        git("add", JUMPPOINT, cwd=wt)
        git("commit", "-qm", f"jumppoint: phase {phase.num} next step", cwd=wt)
        return []

    on_integration(phase, make)
    git("worktree", "remove", "--force", wt_jp, check=False)
    print(f"committed {JUMPPOINT} on {phase.integration}")


MODES = ("by hand", "push + PR", "push + watch CI + merge")
# Only a decision line counts (`- **D<n>:** Merge mode: <mode>`, as grill-requirements writes it),
# so prose that mentions `Merge mode:` (D49 itself, a table row) is neither read nor reported.
MODE_RE = re.compile(r"^- \*\*D\d+:\*\* Merge mode: (.*?)\s*$", re.M)


def merge_mode(commit):
    """D24, D49: the last `Merge mode: <mode>` decision line in REQUIREMENTS at a commit wins;
    no such line means by hand. Returns (mode, ignored lines that name no exact mode)."""
    r = git("show", f"{commit}:docs/REQUIREMENTS.md", check=False)
    found = [m.group(1).rstrip(".") for m in MODE_RE.finditer(r.stdout)]
    exact = [m for m in found if m in MODES]
    return (exact[-1] if exact else "by hand"), [m for m in found if m not in MODES]


CHECK_ATTRIBUTION = os.path.join(HERE, "check_attribution.py")


def attribution_command(phase, base, python="python3"):
    """The attribution check on the phase's own commits (base..phase branch). The by-hand
    report prints it with `python3`; the push modes run it with this script's own interpreter."""
    return [python, CHECK_ATTRIBUTION, "--branch", phase.integration, "--base", base]


def before_push(phase, base):
    """R22.2, D45, D46: run the attribution check on the phase branch before any push.
    Flagged unpushed commits are cleaned in place; the push then sends the cleaned branch.
    Exit 2 (flagged commits already on the remote) doesn't stop the push: they're only
    listed (N6.5), and stopping can't remove them without rewriting remote history.
    Exit 1 (the check failed) stops before anything is pushed."""
    r = subprocess.run(attribution_command(phase, base, python=sys.executable), capture_output=True, text=True)
    if r.returncode not in (0, 2):
        raise RuntimeError(f"attribution check failed; nothing pushed: {(r.stderr or r.stdout).strip()}")
    for line in r.stdout.strip().splitlines():
        print(f"attribution: {line}")
    if r.returncode == 2:
        print("attribution: the commits listed as pushed are already on the remote; "
              "left as they are (never rewritten, N6.5)")


def gh(*args, timeout=None):
    try:
        return subprocess.run(["gh", *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None


def cmd_handover(phase, a):
    """R7.7: hand the finished phase to the default branch by the project's merge mode.
    by hand stops; push + PR pushes and opens a PR; push + watch CI + merge also watches
    CI and merges only on green. Red or pending CI stops with no merge and no fix (D41, N6.4)."""
    tip = phase.tip()
    if not tip or not phase.archived(tip):
        raise Refused(3, f"refused: phase {phase.num} is not archived on {phase.integration}; archive it first")
    base = default_branch()
    if JUMPPOINT not in out("diff", "--name-only", f"{base}...{tip}").split():
        raise Refused(3, f"refused: {JUMPPOINT} isn't committed on {phase.integration}; "
                         f"run jumppoint and land --jumppoint first")
    mode, ignored = merge_mode(tip)
    for line in ignored:
        print(f"ignored `Merge mode: {line}`: not one of {', '.join(MODES)}")
    print(f"merge mode: {mode}")
    if mode == "by hand":
        print(f"nothing pushed; before you push, run the attribution check: "
              f"{' '.join(attribution_command(phase, base))}")
        print(f"then push {phase.integration} and merge it into {base} yourself")
        return
    before_push(phase, base)
    tip = phase.tip()
    r = git("push", "-u", "origin", phase.integration, check=False)
    if r.returncode:
        raise RuntimeError(f"git push: {r.stderr.strip()}")
    print(f"pushed {phase.integration} to origin")
    title = phase.title()
    r = gh("pr", "create", "--base", base, "--head", phase.integration,
           "--title", title,
           "--body", f"Phase {phase.num}: code, archive and JUMPPOINT, built on {phase.integration}.")
    if r.returncode:
        raise RuntimeError(f"gh pr create: {(r.stderr or r.stdout).strip()}")
    pr = r.stdout.strip().splitlines()[-1]
    print(f"opened {pr}")
    if mode == "push + PR":
        return
    r = gh("pr", "checks", pr, "--watch", timeout=a.ci_timeout)
    if r is None:
        raise Refused(3, f"CI still pending on {pr} after {a.ci_timeout:g}s; not merged, no fix attempted")
    if r.returncode:
        state = "pending" if r.returncode == 8 else "failed"
        raise Refused(3, f"CI {state} on {pr}; not merged, no fix attempted:\n{(r.stdout + r.stderr).strip()}")
    r = gh("pr", "merge", pr, "--merge")
    if r.returncode:
        raise RuntimeError(f"gh pr merge: {(r.stderr or r.stdout).strip()}")
    print(f"CI green; merged {pr}")


LAND_KINDS = {"fixes": land_fixes, "jumppoint": land_jumppoint}  # `land --fixes`, `land --jumppoint`


def land_kind(a):
    """What `land` was asked to land: the review fixes, the JUMPPOINT worktree, or a task."""
    return next((k for k in LAND_KINDS if getattr(a, k)), "task")


def cmd_land(phase, a):
    if land_kind(a) in LAND_KINDS:
        return LAND_KINDS[land_kind(a)](phase)
    task = a.task.zfill(2)
    branch = phase.task_branch(task)
    wt_task = phase.worktree(task)
    if not rev(f"refs/heads/{branch}"):
        raise Refused(3, f"refused: branch {branch} does not exist")
    if os.path.isdir(wt_task) and out("status", "--porcelain", cwd=wt_task):
        raise Refused(3, f"refused: {wt_task} has uncommitted changes; commit them first")
    tag, held, _, path = phase.tasks(phase.tip())[task]
    if tag != "🟡" or held != branch:
        raise Refused(3, f"refused: task {task} is `{tag}` held by {held}, not claimed by {branch}")

    def make(wt, _tasks):
        r = git("merge", "--no-ff", "-q", "-m", f"merge: phase {phase.num} task {task}", branch,
                cwd=wt, check=False)
        if r.returncode:
            git("merge", "--abort", cwd=wt, check=False)
            raise Refused(3, f"refused: {branch} conflicts with the tip; merge {phase.integration} "
                             f"into {branch} in {wt_task}, resolve, rerun the tests, commit, then land again")
        body = open(os.path.join(wt, path), encoding="utf-8").read()
        status = "built" if re.search(r"^- \[ \]", body, re.M) else "verified"
        lines = set_status(wt, phase, task, status, phase.integration)
        git("add", "docs", cwd=wt)
        tag = update_status.STATUSES[status][0]
        git("commit", "-qm", f"status: phase {phase.num} task {task} {tag}", cwd=wt)
        return lines

    lines = on_integration(phase, make)
    remove(phase, task)
    print("\n".join(lines))
    print(f"landed {task} on {phase.integration}")


def remove(phase, task):
    wt = phase.worktree(task)
    if os.path.isdir(wt):
        git("worktree", "remove", "--force", wt, check=False)
    git("branch", "-D", phase.task_branch(task), check=False)


def cmd_cleanup(phase, a):
    """Only the tasks this run claimed: another window's fresh claim has no commits
    yet either, and must not be mistaken for an abandoned one."""
    if not a.tasks:
        raise RuntimeError("cleanup needs --tasks: the tasks this run claimed")
    tip = phase.tip()
    kept = []
    mine = {t.strip().zfill(2) for t in a.tasks.split(",") if t.strip()}
    for b in out("for-each-ref", "--format=%(refname:short)", f"refs/heads/{phase.integration}-t*").split():
        task = b.rsplit("-t", 1)[1]
        if task not in mine:
            print(f"left {b}: not claimed by this run")
            continue
        if tip and git("merge-base", "--is-ancestor", b, tip, check=False).returncode == 0:
            tag, held, _, _ = phase.tasks(tip).get(task, ("?", None, [], None))
            if tag == "🟡" and held == b:
                def make(wt, _tasks, task=task):
                    lines = set_status(wt, phase, task, "ready", phase.integration)
                    git("add", "docs", cwd=wt)
                    git("commit", "-qm", f"release: phase {phase.num} task {task}", cwd=wt)
                    return lines
                on_integration(phase, make)
                print(f"released {task}: its branch {b} had no work")
            remove(phase, task)
            print(f"removed {b}")
        else:
            kept.append(b)
            print(f"kept {b} at {phase.worktree(task)}: it has commits not on {phase.integration}")
    git("worktree", "prune")
    left = os.path.join(toplevel(), WORKTREES)
    if os.path.isdir(left) and not os.listdir(left):
        os.rmdir(left)
    if not kept:
        print(f"no worktrees left for this run's tasks ({', '.join(sorted(mine))})")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["status", "claim", "land", "cleanup", "fix", "archive", "jumppoint", "handover"])
    p.add_argument("--phase", required=True)
    p.add_argument("--task")
    p.add_argument("--tasks", help="comma list of task numbers: the targets (status) or the tasks this run claimed (cleanup)")
    p.add_argument("--fixes", action="store_true", help="land: merge the review-fixes branch")
    p.add_argument("--stack", action="store_true",
                   help="claim: start a new phase branch from its built, unmerged blocker's branch (D42)")
    p.add_argument("--base", help="claim, status: the branch a new phase branch starts from, when a "
                                  "docs/flows/dev-*.md override names one (default: the default branch)")
    p.add_argument("--jumppoint", action="store_true", help="land: commit the jumppoint worktree's JUMPPOINT")
    p.add_argument("--ci-timeout", type=float, default=3600,
                   help="handover: seconds to wait for CI before stopping as pending (default 3600)")
    p.add_argument("--choices", nargs="*", help="archive: notable choices that aren't D-ids, for HISTORY")
    p.add_argument("--idle-hours", type=float, default=24,
                   help="a claim whose branch has no commit for this long is stale (default 24)")
    a = p.parse_args(argv)
    if (a.command == "claim" or a.command == "land" and land_kind(a) == "task") and not a.task:
        p.error(f"{a.command} needs --task")
    os.chdir(toplevel())
    try:
        phase = Phase(a.phase)
        {"status": cmd_status, "claim": cmd_claim, "land": cmd_land, "cleanup": cmd_cleanup,
         "fix": cmd_fix, "archive": cmd_archive, "jumppoint": cmd_jumppoint,
         "handover": cmd_handover}[a.command](phase, a)
    except Refused as e:
        print(e)
        return e.code
    except RuntimeError as e:
        print(f"phase_git: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
