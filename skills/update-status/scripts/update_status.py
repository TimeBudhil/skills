#!/usr/bin/env python3
"""update-status: the only writer of progress marks.

Sets one task's Status line (the claim included). Stdlib only.
"""
import argparse
import glob
import os
import re
import sys

STATUSES = {
    "ready": ("⬜", "ready"),
    "in-progress": ("🟡", "in progress"),
    "built": ("🔵", "built, not verified"),
    "verified": ("✅", "verified"),
}
ALIASES = {"⬜": "ready", "🟡": "in-progress", "🔵": "built", "✅": "verified",
           "in progress": "in-progress", "done": "verified"}

STATUS_RE = re.compile(r"^\*\*Status:\*\* `(?P<tag>.)` (?P<word>[^(\n]*?)"
                       r"(?: \(branch `(?P<branch>[^`]*)`\))?\s*$", re.M)


def fail(msg):
    print(f"update-status: {msg}", file=sys.stderr)
    sys.exit(1)


def find_task(docs, phase, task):
    hits = glob.glob(os.path.join(docs, "phases", f"{phase}-*", "tasks", f"{task}-*.md"))
    if len(hits) != 1:
        fail(f"expected one task file for phase {phase} task {task}, found {len(hits)}")
    return hits[0]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def status_line(status, branch):
    tag, word = STATUSES[status]
    line = f"**Status:** `{tag}` {word}"
    if branch and status != "ready":
        line += f" (branch `{branch}`)"
    return line


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--docs", default="docs")
    p.add_argument("--phase", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--status", required=True)
    p.add_argument("--branch")
    p.add_argument("--force", action="store_true",
                   help="manual fix: override a claim or reopen a finished task")
    a = p.parse_args(argv)
    status = ALIASES.get(a.status, a.status)
    if status not in STATUSES:
        fail(f"unknown status {a.status!r}; use one of {', '.join(STATUSES)}")
    path = find_task(a.docs, a.phase.zfill(2), a.task.zfill(2))
    text = read(path)
    m = STATUS_RE.search(text)
    if not m:
        fail(f"no **Status:** line in {path}")
    held_by = m["branch"]
    if status == "in-progress":
        if not a.branch:
            fail("a claim (in-progress) needs --branch")
        if m["tag"] == "🟡" and held_by and held_by != a.branch and not a.force:
            fail(f"refused: phase {a.phase} task {a.task} is already claimed by branch "
                 f"`{held_by}` (use --force to take it over, or set it ready to release it)")
        if m["tag"] in ("🔵", "✅") and not a.force:
            fail(f"refused: phase {a.phase} task {a.task} is already `{m['tag']}`; "
                 f"use --force to reopen it")
    new = status_line(status, a.branch or held_by)
    write(path, text[:m.start()] + new + text[m.end():])
    print(f"task {a.phase}/{a.task}: `{m['tag']}` -> `{STATUSES[status][0]}`")


if __name__ == "__main__":
    main()
