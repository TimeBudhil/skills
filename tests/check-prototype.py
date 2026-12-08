#!/usr/bin/env python3
"""Checks what a prototype run leaves (phase 06 task 13: R16.2, R16.3; D32, D33).

Test seam D20: run the skill headless on a throwaway project, then check only what it leaves.

Usage:
  python3 tests/check-prototype.py <fixture-before> <fixture-after> [--settled]
      R16.2: at least one prototypes folder exists; `git status` shows no prototype files;
             each prototypes folder is ignored and .gitignore names it.
      R16.3: HISTORY gained exactly one entry, and it names the prototypes folder; docs/
             changed nowhere but HISTORY and REQUIREMENTS. With --settled: the entry's
             D-id line greps to a new decision line in REQUIREMENTS, the only line added there.
Exits non-zero if any check fails.
"""
import os
import pathlib
import re
import subprocess
import sys

fail = 0


def check(ok, msg):
    global fail
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fail = 1


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def text(path):
    return path.read_text() if path.exists() else ""


def prototype_dirs(root):
    out = []
    for dirpath, dirnames, _ in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        if os.path.basename(dirpath) == "prototypes":
            out.append(pathlib.Path(dirpath).relative_to(root))
            dirnames[:] = []
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    settled = "--settled" in sys.argv
    before, after = map(pathlib.Path, args)

    # R16.2
    dirs = prototype_dirs(after)
    check(bool(dirs), f"a prototypes folder exists ({', '.join(map(str, dirs)) or 'none'})")
    status = git(after, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    leaked = [l for l in status if "prototype" in l.lower()]
    check(not leaked, "git status shows no prototype files" + (f": {leaked}" if leaked else ""))
    gitignore = text(after / ".gitignore")
    for d in dirs:
        ignored = git(after, "check-ignore", "-q", str(d)).returncode == 0
        check(ignored, f"{d} is ignored by git")
        check("prototypes" in gitignore, f".gitignore names the prototypes folder ({d})")

    # R16.3
    hb, ha = text(before / "docs/HISTORY.md"), text(after / "docs/HISTORY.md")
    check(ha.startswith(hb), "HISTORY was only appended to")
    added = ha[len(hb):] if ha.startswith(hb) else ""
    heads = re.findall(r"^## .*$", added, re.M)
    check(len(heads) == 1, f"HISTORY gained exactly one entry ({len(heads)}: {heads})")
    check("prototypes/" in added, "the HISTORY entry names the prototypes folder")

    changed = set()
    for base, dirs_, files in os.walk(after / "docs"):
        for f in files:
            p = pathlib.Path(base, f).relative_to(after)
            if text(before / p) != text(after / p):
                changed.add(str(p))
    for base, dirs_, files in os.walk(before / "docs"):
        for f in files:
            p = pathlib.Path(base, f).relative_to(before)
            if not (after / p).exists():
                changed.add(str(p))
    extra = changed - {"docs/HISTORY.md", "docs/REQUIREMENTS.md"}
    check(not extra, "docs/ changed only in HISTORY and REQUIREMENTS" + (f": {sorted(extra)}" if extra else ""))

    rb = text(before / "docs/REQUIREMENTS.md").splitlines()
    ra = text(after / "docs/REQUIREMENTS.md").splitlines()
    new_lines = [l for l in ra if l not in rb and not l.startswith("_Last updated")]
    if settled:
        ids = re.findall(r"^- \*\*(D\d+):\*\*", added, re.M)
        check(len(ids) == 1, f"the HISTORY entry has one D-id line ({ids})")
        if ids:
            d = ids[0]
            check(any(l.startswith(f"- **{d}:**") for l in ra), f"{d} greps to a decision line in REQUIREMENTS")
            check(not any(l.startswith(f"- **{d}:**") for l in rb), f"{d} is a new ID")
        check(len(new_lines) == 1, f"REQUIREMENTS gained only the decision line ({len(new_lines)} new lines)")
    else:
        check(not new_lines, "REQUIREMENTS unchanged for a lesson")

    sys.exit(fail)


if __name__ == "__main__":
    main()
