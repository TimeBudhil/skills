#!/usr/bin/env python3
"""Checks for phase 04 task 02 (R7.1, R7.2, R7.4, N3.2): the implement-phase tracer.

Test seam D20: run the skill on a fixture, then check only what it leaves (docs and branches).

Usage:
  python3 tests/check-implement-phase.py            # static checks on skills/implement-phase
  python3 tests/check-implement-phase.py <fixture>  # also check a fixture made by
      tests/make-implement-phase-fixture.sh after `/implement-phase 01` ran in it:
      - every task is claimed (a docs-only commit moving it to 🟡) before any later work,
      - task 03 is claimed only once 01 and 02 are ✅ in that commit's tree,
      - every task ends ✅ with the integration branch on its Status line, and its
        checklist ticked,
      - main is still at `fixture-base`, and no other branch carries commits.
Exits non-zero if any check fails.
"""
import json
import os
import re
import subprocess
import sys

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
    refs = set(re.findall(r'Skill tool with `?"?(?:budhil-thijm-skills:)?([a-z-]+)', text))
    refs |= set(re.findall(r"`/([a-z-]+)`", text))
    refs |= set(re.findall(r"the `([a-z-]+)` skill", text))
    check(refs - pack == set() and {"update-status", "tdd"} <= refs,
          f"calls update-status and tdd, and only pack skills (N3.2): {sorted(refs)}")
    body = "\n".join(l for l in text.splitlines() if "Adapted from Matt Pocock" not in l)
    check(not re.search(r"mattpocock|implement-spec|code-review|to-tickets|issue tracker", body, re.I),
          "no outside plugin, skill or tracker named (N3.2)")
    check("update_status.py" in text or "update-status" in text, "claims and moves status through update-status")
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


def fixture(root):
    check(git(root, "rev-parse", "main") == git(root, "rev-parse", "fixture-base^{commit}"),
          "main is untouched (no commit on the default branch)")
    if not check(git(root, "rev-parse", "--verify", "-q", BRANCH) != "", f"integration branch {BRANCH} exists"):
        return
    others = [b for b in git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
              if b not in ("main", BRANCH) and git(root, "rev-list", "--count", f"{BRANCH}..{b}") != "0"]
    check(not others, f"commits land only on the integration branch (others: {others})")

    commits = git(root, "rev-list", "--reverse", "--first-parent", f"fixture-base..{BRANCH}").split()
    prev = tags_at(root, "fixture-base")
    first_move, claim_at = {}, {}
    for i, c in enumerate(commits):
        cur = tags_at(root, c)
        files = git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", c).split()
        for n in TASKS:
            if cur[n][0] != prev[n][0] and n not in first_move:
                first_move[n] = (i, cur[n][0], files, cur)
        prev = cur
    for n in TASKS:
        if not check(n in first_move, f"task {n} changes status on {BRANCH}"):
            continue
        i, tag, files, tree = first_move[n]
        check(tag == "🟡" and all(f.startswith("docs/") for f in files),
              f"task {n} is claimed (docs-only commit to 🟡) before work: got {tag} touching {files}")
        claim_at[n] = tree
    if "03" in claim_at:
        t = claim_at["03"]
        check(t["01"][0] == "✅" and t["02"][0] == "✅",
              f"task 03 starts only after 01 and 02 are ✅ (at its claim: 01 {t['01'][0]}, 02 {t['02'][0]})")
    end = tags_at(root, BRANCH)
    for n, slug in TASKS.items():
        check(end[n] == ("✅", BRANCH), f"task {n} ends ✅ with branch {BRANCH}: got {end[n]}")
        body = git(root, "show", f"{BRANCH}:docs/phases/01-calc/tasks/{slug}.md")
        check("- [x]" in body and "- [ ]" not in body, f"task {n} checklist ticked")
    plan = git(root, "show", f"{BRANCH}:docs/PLAN.md")
    check("| 01 | Calc | R1 | | none | `✅` |" in plan, "PLAN row for phase 01 is ✅ (status current)")


static()
if len(sys.argv) > 1:
    fixture(os.path.abspath(sys.argv[1]))
sys.exit(1 if failed else 0)
