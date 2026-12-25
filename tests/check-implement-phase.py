#!/usr/bin/env python3
"""Checks for implement-phase: phase 04 task 02 (R7.1, R7.2, R7.4, N3.2), task 03
(subset, claims, stale claims) and task 04 (concurrent implementers in worktrees).

Test seam D20: run the skill on a fixture, then check only what it leaves (docs and branches).

Usage:
  python3 tests/check-implement-phase.py                      # static checks on skills/implement-phase
  python3 tests/check-implement-phase.py <fixture> [mode] [log...]
      Also check a fixture made by tests/make-implement-phase-fixture.sh after a run.
      Every mode:
      - every task that moved was first claimed (a docs-only commit to 🟡) before its work,
        and claimed exactly once (no two windows build one task),
      - task 03 is claimed only once 01 and 02 are ✅ in that commit's tree,
      - main is still at `fixture-base`, no other branch carries commits, no worktree
        or task branch is left, and the tests pass at the integration tip.
      mode `whole` (default; `/implement-phase 01`): every task ends ✅ with the integration
        branch on its Status line, its checklist ticked, merged from its own branch; 01 and
        02 were both claimed, on their own task branches, before either merged back, and
        their commits overlap in time.
      mode `subset` (fixture made with `--stale 03`; `/implement-phase 01 02,03`): only 02
        is built; 01 is untouched; 03 keeps its stale claim, and the log reports it.
      mode `two-window` (two `/implement-phase 01` runs at once): as `whole`, without
        the concurrency checks.
      mode `archive` (task 06; `/implement-phase 01` run to the end): as `whole` up to the
        commit before the archive; then the archive commit appends the HISTORY entry and
        deletes docs/phases/01-calc/ together, PLAN shows phase 01 on one line, the JUMPPOINT
        commit follows it at the tip and changes only docs/JUMPPOINT.md, and the log ran
        review-phase before archiving and didn't end by offering update-jumppoint (D30).
Exits non-zero if any check fails.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "implement-phase", "SKILL.md")
BRANCH = "phase/01-calc"
TASKS = {"01": "01-add", "02": "02-mul", "03": "03-both"}
STATUS_RE = re.compile(r"^\*\*Status:\*\* `(.)`[^\n]*?(?:\(branch `([^`]*)`\))?$", re.M)
failed = False


def check(ok, msg):
    global failed
    print(("PASS  " if ok else "FAIL  ") + msg)
    failed |= not ok
    return ok


def static():
    if not check(os.path.isfile(SKILL), "skills/implement-phase/SKILL.md exists"):
        return
    text = open(SKILL, encoding="utf-8").read()
    check(re.search(r"^name: implement-phase$", text, re.M), "frontmatter name is implement-phase")
    check(re.search(r"^_Adapted from Matt Pocock's `implement-spec` skill \(MIT", text, re.M),
          "names its Pocock source near the top (R1.3)")
    pack = set(os.listdir(os.path.join(ROOT, "skills")))
    refs = set(re.findall(r'Skill tool with `?"?(?:[a-z-]*skills:)?([a-z-]+)', text))
    refs |= set(re.findall(r"`/([a-z-]+)`", text))
    refs -= {"wait-what"}  # a free-text answer token (CONVENTIONS § Free-text answers), not a skill
    refs |= set(re.findall(r"the `([a-z-]+)` skill", text))
    check(refs - pack == set() and {"update-status", "tdd", "review-phase"} <= refs,
          f"calls update-status and tdd, and only pack skills (N3.2): {sorted(refs)}")
    body = "\n".join(l for l in text.splitlines() if "Adapted from Matt Pocock" not in l)
    check(not re.search(r"mattpocock|implement-spec|code-review|to-tickets|issue tracker", body, re.I),
          "no outside plugin, skill or tracker named (N3.2)")
    check("update_status.py" in text or "update-status" in text, "claims and moves status through update-status")
    check(os.path.isfile(os.path.join(ROOT, "skills", "implement-phase", "scripts", "phase_git.py"))
          and "phase_git.py" in text, "claims, lands and cleans up through scripts/phase_git.py")
    check("archive --phase" in text and "§ Archiving a phase" in text,
          "archives through the script, following CONVENTIONS § Archiving a phase (R7.5)")
    check("§ Offer protocol" in text, "ends with CONVENTIONS § Offer protocol")
    plugin = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    check("skills" not in plugin or any("implement-phase" in s for s in plugin["skills"]),
          "plugin.json lists the skill if it lists skills")


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True).stdout.strip()


def tags_at(root, rev):
    out = {}
    for num, slug in TASKS.items():
        m = STATUS_RE.search(git(root, "show", f"{rev}:docs/phases/01-calc/tasks/{slug}.md"))
        out[num] = (m.group(1), m.group(2)) if m else ("?", None)
    return out


def tests_pass(root):
    with tempfile.TemporaryDirectory() as tmp:
        wt = os.path.join(tmp, "tip")
        git(root, "worktree", "add", "-q", "--detach", wt, BRANCH)
        r = subprocess.run([sys.executable, "-m", "unittest"], cwd=wt, capture_output=True, text=True)
        git(root, "worktree", "remove", "--force", wt)
    last = (r.stderr.strip().splitlines() or [""])[-1]
    check(r.returncode == 0, f"the tests pass at the integration tip ({last})")


def window_actions(log):
    """From a `claude -p --output-format stream-json --verbose` log: the tasks this window's
    own claim calls won, and the tasks whose worktree its implementer briefs name."""
    claimed, briefed = set(), set()
    for line in open(log, encoding="utf-8", errors="replace"):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("parent_tool_use_id"):
            continue  # a subagent's own traffic
        for c in (e.get("message") or {}).get("content") or []:
            if not isinstance(c, dict):
                continue
            if e.get("type") == "assistant" and c.get("type") == "tool_use" and c.get("name") == "Agent":
                briefed |= set(re.findall(r"\.worktrees/01-calc-t(\d\d)", c["input"].get("prompt", "")))
            if e.get("type") == "user" and c.get("type") == "tool_result":
                t = c["content"] if isinstance(c["content"], str) else \
                    " ".join(x.get("text", "") for x in c["content"] if isinstance(x, dict))
                claimed |= set(re.findall(r"^claimed (\d\d) branch", t, re.M))
    return claimed, briefed


def fixture(root, mode, logs):
    check(git(root, "rev-parse", "main") == git(root, "rev-parse", "fixture-base^{commit}"),
          "main is untouched (no commit on the default branch)")
    if not check(git(root, "rev-parse", "--verify", "-q", BRANCH) != "", f"integration branch {BRANCH} exists"):
        return
    heads = git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
    others = [b for b in heads if b not in ("main", BRANCH)
              and git(root, "rev-list", "--count", f"{BRANCH}..{b}") != "0"]
    check(not others, f"commits land only on the integration branch (others: {others})")
    check(not [b for b in heads if b.startswith(BRANCH + "-t")], "no task branch is left")
    wts = [l for l in git(root, "worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    left = os.path.join(root, ".worktrees")
    check(len(wts) == 1 and not (os.path.isdir(left) and os.listdir(left)),
          f"no worktrees remain after the run: {wts}")

    ref = BRANCH
    if mode == "archive":
        ref = archived(root, logs)
        if not ref:
            return
    commits = git(root, "rev-list", "--reverse", "--first-parent", f"fixture-base..{ref}").split()
    prev = start = tags_at(root, "fixture-base")
    first_move, claim_at, merged_at = {}, {}, {}
    claims = {n: [] for n in TASKS}
    for i, c in enumerate(commits):
        cur = tags_at(root, c)
        files = git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", c).split()
        for n in TASKS:
            if cur[n][0] != prev[n][0] and n not in first_move:
                first_move[n] = (i, cur[n][0], files, cur)
            if cur[n][0] == "🟡" and prev[n][0] != "🟡":
                claims[n].append((i, cur[n][1]))
        m = re.match(r"merge: phase 01 task (\d\d)$", git(root, "log", "-1", "--format=%s", c))
        if m:
            merged_at[m.group(1)] = (i, c)
        prev = cur
    for n in sorted(first_move):
        i, tag, files, tree = first_move[n]
        check(tag == "🟡" and all(f.startswith("docs/") for f in files),
              f"task {n} is claimed (docs-only commit to 🟡) before work: got {tag} touching {files}")
        claim_at[n] = tree
        check(len(claims[n]) == 1, f"task {n} is claimed exactly once: {claims[n]}")
    if "03" in claim_at:
        t = claim_at["03"]
        check(t["01"][0] == "✅" and t["02"][0] == "✅",
              f"task 03 starts only after 01 and 02 are ✅ (at its claim: 01 {t['01'][0]}, 02 {t['02'][0]})")
    tests_pass(root)
    end = tags_at(root, ref)

    if mode in ("whole", "two-window", "archive"):
        for n, slug in TASKS.items():
            check(end[n] == ("✅", BRANCH), f"task {n} ends ✅ with branch {BRANCH}: got {end[n]}")
            body = git(root, "show", f"{ref}:docs/phases/01-calc/tasks/{slug}.md")
            check("- [x]" in body and "- [ ]" not in body, f"task {n} checklist ticked")
            check(n in merged_at, f"task {n} came back through a merge of its own branch")
        plan = git(root, "show", f"{ref}:docs/PLAN.md")
        check("| 01 | Calc | R1 | | none | `✅` |" in plan, "PLAN row for phase 01 is ✅ (status current)")
    if mode in ("whole", "archive") and all(n in merged_at and claims[n] for n in ("01", "02")):
        first_merge = min(merged_at["01"][0], merged_at["02"][0])
        check(claims["01"][0][0] < first_merge and claims["02"][0][0] < first_merge,
              "01 and 02 were both claimed before either merged back (run concurrently)")
        check({claims["01"][0][1], claims["02"][0][1]} == {BRANCH + "-t01", BRANCH + "-t02"},
              f"01 and 02 were built on their own task branches: {claims['01']}, {claims['02']}")
        spans = {}
        for n in ("01", "02"):
            c = merged_at[n][1]
            times = [int(t) for t in git(root, "log", "--format=%ct", f"{c}^1..{c}^2").split()]
            spans[n] = (min(times), max(times)) if times else (0, -1)
        a, b = spans["01"], spans["02"]
        check(a[0] <= b[1] and b[0] <= a[1], f"01's and 02's commits overlap in time: {spans}")
    if mode == "two-window":
        for log in logs:
            claimed, briefed = window_actions(log)
            check(briefed <= claimed,
                  f"{os.path.basename(log)}: briefs implementers only for tasks it claimed itself "
                  f"(claimed {sorted(claimed)}, briefed {sorted(briefed)})")
    if mode == "subset":
        check(end["02"] == ("✅", BRANCH), f"listed frontier task 02 is built: {end['02']}")
        check(end["01"] == start["01"] and "01" not in first_move, f"unlisted task 01 is untouched: {end['01']}")
        check(end["03"] == start["03"] == ("🟡", BRANCH + "-t03") and "03" not in first_move,
              f"the stale claim on 03 is kept, not taken: {end['03']}")
        text = "".join(open(l, encoding="utf-8", errors="replace").read() for l in logs)
        check(bool(re.search(r"stale", text, re.I)) and BRANCH + "-t03" in text,
              "the run reports 03's stale claim and its branch to the user")


def archived(root, logs):
    """Archive checks (task 06: R7.5, N6.1). Returns the commit before the archive."""
    subj = git(root, "log", "-1", "--format=%s", BRANCH)
    changed = git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", BRANCH).split()
    check(subj == "jumppoint: phase 01 next step" and changed == ["docs/JUMPPOINT.md"],
          f"the integration tip is the JUMPPOINT commit, changing only JUMPPOINT (D30): {subj!r} {changed}")
    archive = BRANCH + "~1"
    subj = git(root, "log", "-1", "--format=%s", archive)
    if not check(subj == "archive: phase 01 Calc", f"the commit before it is the archive commit: {subj!r}"):
        return None
    files = git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", archive).split()
    check("docs/HISTORY.md" in files and "docs/phases/01-calc/phase.md" in files,
          "HISTORY entry and folder deletion are one commit")
    history = git(root, "show", f"{BRANCH}:docs/HISTORY.md")
    check(re.search(r"(?m)^## \d{4}-\d\d-\d\d: Phase 01 Calc archived \(R1\)$", history)
          and f"- **Branch:** {BRANCH}" in history, "HISTORY has the phase's summary")
    check(git(root, "ls-tree", "--name-only", BRANCH, "docs/phases/") == "", "the phase folder is gone")
    plan = git(root, "show", f"{BRANCH}:docs/PLAN.md")
    check("## 01:" not in plan and [l for l in plan.splitlines() if "Calc" in l]
          == ["| 01 | Calc | R1 | | none | `✅` |"], "PLAN shows the phase on one line")
    text = "".join(open(l, encoding="utf-8", errors="replace").read() for l in logs)
    i_review = text.find('"skill":"budhilthijm-skills:review-phase"')
    i_archive = text.find("archive --phase")
    check(0 <= i_review < i_archive, "review-phase ran (Skill tool) before the archive")
    results = [json.loads(l).get("result", "") for l in text.splitlines() if '"type":"result"' in l]
    last = results[-1] if results else ""
    check(bool(last) and not re.search(r"update[- ]jumppoint[^.\n]*\?", last, re.I),
          "the run ends without the update-jumppoint offer (D30)")
    return archive + "^1"


static()
if len(sys.argv) > 1:
    fixture(os.path.abspath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "whole", sys.argv[3:])
sys.exit(1 if failed else 0)
