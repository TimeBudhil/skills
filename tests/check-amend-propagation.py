#!/usr/bin/env python3
"""Check the docs an amend run left on a git fixture (phase 05 task 02, R11.3).

  check-amend-propagation.py <fixture> reword <ID>
  check-amend-propagation.py <fixture> move <OLD-ID>

The fixture is a git repo whose HEAD is the docs before the run. The expected
blast radius comes from propagate.py run on HEAD's docs; the checks then read
the working tree:
  - the ID keeps its row (reword) or is retired with "moved to <new>" (move);
  - HISTORY gained exactly one entry, with the old text, and lost nothing;
  - every started doc in the blast radius carries a stale flag naming the ID and
    the entry's date, and changed by nothing else; started PLAN rows unchanged;
  - at least one unstarted doc in the blast radius was updated (all are listed);
  - coverage: every live In-Scope R-id in exactly one phase (propagate.py);
  - move: the new R-id sits in an unstarted phase.
Exit 1 if any check fails.
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROPAGATE = os.path.join(ROOT, "skills", "amend", "scripts", "propagate.py")
failed = []


def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        failed.append(msg)


def git(fx, *args):
    return subprocess.run(["git", "-C", fx, *args], capture_output=True, text=True).stdout


def propagate(docs, ids):
    return subprocess.run([sys.executable, PROPAGATE, "--docs", docs, "--ids", ",".join(ids)],
                          capture_output=True, text=True).stdout.splitlines()


def head_docs(fx, tmp):
    subprocess.run(f"git -C '{fx}' archive HEAD docs | tar -x -C '{tmp}'", shell=True, check=True)
    return os.path.join(tmp, "docs")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(fx, mode, rid):
    docs = os.path.join(fx, "docs")
    old_hist = git(fx, "show", "HEAD:docs/HISTORY.md")
    hist = read(os.path.join(docs, "HISTORY.md"))
    check(hist.startswith(old_hist), "HISTORY kept every old byte (append-only)")
    added = hist[len(old_hist):]
    heads = re.findall(r"^## (\d{4}-\d\d-\d\d): .*$", added, re.M)
    check(len(heads) == 1, f"HISTORY gained exactly one entry (got {len(heads)})")
    date = heads[0] if heads else "????"
    check(f"**{rid} old text:**" in added, f"the entry has {rid}'s old text")
    req = read(os.path.join(docs, "REQUIREMENTS.md"))

    ids = [rid]
    if mode == "reword":
        check(re.search(rf"^(\| {re.escape(rid)} \||- \*\*{re.escape(rid)}[:*])", req, re.M) is not None,
              f"{rid} keeps its row")
        old_req = git(fx, "show", "HEAD:docs/REQUIREMENTS.md")
        line = lambda t: next((l for l in t.splitlines() if l.startswith((f"| {rid} |", f"- **{rid}:", f"- **{rid}: "))), "")
        check(line(req) != line(old_req), f"{rid}'s text changed")
    else:
        m = re.search(rf"^- \*\*{re.escape(rid)}[:*].*_Retired {date}: moved to (R\d+(?:\.\d+)?)\._", req, re.M)
        check(m is not None, f"{rid} is retired with a pointer to its new ID")
        new = m.group(1) if m else "R?"
        cap = new.split(".")[0]
        check(re.search(rf"^### {cap}: .*`⬜`$", req, re.M) is not None or "." in new,
              f"{new} is a new In-Scope capability")
        check(re.search(rf"^\| {re.escape(cap)}\.1 \|", req, re.M) is not None, f"{cap} has a child row")
        ids.append(new)

    with tempfile.TemporaryDirectory() as tmp:
        before = propagate(head_docs(fx, tmp), ids)
    stale = [l.rsplit(": ", 1)[1] for l in before if l.startswith("stale ") and l.endswith(".md")]
    update = [l for l in before if l.startswith("update ")]
    check(bool(stale), f"the blast radius has started docs to flag: {stale}")
    check(bool(update), f"the blast radius has unstarted items to update: {update}")
    for rel in stale:
        text = read(os.path.join(docs, rel))
        flags = [l for l in text.splitlines() if l.startswith("**Stale:**")]
        check(any(date in l and re.search(rf"(?<![A-Za-z0-9.]){re.escape(i)}(?!\d)", l) for l in flags for i in ids),
              f"{rel} carries a stale flag naming the ID and {date}")
        diff = git(fx, "diff", "-U0", "--", f"docs/{rel}")
        changed = [l for l in diff.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        check(all(l.startswith("+") and (l == "+" or l.startswith("+**Stale:**")) for l in changed),
              f"{rel} changed by its flag only")
    changed_files = set(git(fx, "diff", "--name-only").split())
    def places(line):  # "update phase 02 (unstarted): PLAN, phases/…" or "update PLAN Not planned"
        where = line.split(": ", 1)[1] if ": " in line else "PLAN"
        return [p.strip() for p in where.split(",")]

    updated = [l for l in update if any(f"docs/{p}" in changed_files or (p == "PLAN" and "docs/PLAN.md" in changed_files)
                                        for p in places(l))]
    for l in update:
        print(f"      {'updated' if l in updated else 'left as is'}: {l}")
    check(bool(updated), "at least one unstarted item in the blast radius was updated")
    old_plan = git(fx, "show", "HEAD:docs/PLAN.md").splitlines()
    plan = read(os.path.join(docs, "PLAN.md")).splitlines()
    for row in [l for l in old_plan if re.match(r"^\| \d\d \|.*`[🟡🔵✅]` \|$", l)]:
        check(row in plan, f"started PLAN row unchanged: {row[:40]}")
    after = propagate(docs, ids)
    cov = [l for l in after if l.startswith("coverage:")]
    check(cov == ["coverage: ok"], f"coverage after the run: {cov}")
    if mode == "move":
        rows = [l for l in plan if re.match(r"^\| \d\d \|", l) and
                re.search(rf"(?<![A-Za-z0-9.]){re.escape(cap)}(?!\d)", l.split("|")[3])]
        check(len(rows) == 1 and rows[0].rstrip().endswith("`⬜` |"), f"{cap} sits in one unstarted phase: {rows}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
