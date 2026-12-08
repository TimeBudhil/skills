#!/usr/bin/env python3
"""Checks what a prototype run leaves (phase 06 tasks 13 and 14: R16.2, R16.3, R16.4, N1.6; D32-D34).

Test seam D20: run the skill headless on a throwaway project, then check only what it leaves.

Usage:
  python3 tests/check-prototype.py <fixture-before> <fixture-after> [--settled]
                                   [--visual-identity <run.jsonl>]
      R16.2: at least one prototypes folder exists; `git status` shows no prototype files;
             each prototypes folder is ignored and .gitignore names it.
      R16.3: HISTORY gained exactly one entry, and it names the prototypes folder; docs/
             changed nowhere but HISTORY and REQUIREMENTS. With --settled: the entry's
             D-id line greps to a new decision line in REQUIREMENTS, the only line added there.
      --visual-identity (task 14, after a UI run whose user said yes to the offer):
      R16.4: docs/VISUAL-IDENTITY.md exists with the template's ## headings, exactly and in
             order, names the D-id, and in the run's transcript the offer was asked (a question
             naming VISUAL-IDENTITY) after the decision was written and before the doc was.
      N1.6:  the doc is at most 60 lines. docs/ may then also change in VISUAL-IDENTITY.md.
Exits non-zero if any check fails.
"""
import json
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
    argv = sys.argv[1:]
    log = None
    if "--visual-identity" in argv:
        i = argv.index("--visual-identity")
        log = pathlib.Path(argv[i + 1])
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    settled = "--settled" in argv
    before, after = map(pathlib.Path, args)

    # R16.2
    dirs = prototype_dirs(after)
    check(bool(dirs), f"a prototypes folder exists ({', '.join(map(str, dirs)) or 'none'})")
    status = git(after, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    leaked = [l for l in status if "prototype" in l.lower()]
    check(not leaked, "git status shows no prototype files" + (f": {leaked}" if leaked else ""))
    gitignore = text(after / ".gitignore")
    for d in dirs:
        # The folder a run uses is prototypes/<slug>/ (rule 1), so check each slug folder;
        # a rule that covers the whole prototypes folder covers them too.
        slugs = [d / c.name for c in sorted((after / d).iterdir())] or [d]
        for s in slugs:
            ignored = git(after, "check-ignore", "-q", str(s)).returncode == 0
            check(ignored, f"{s} is ignored by git")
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
    allowed = {"docs/HISTORY.md", "docs/REQUIREMENTS.md"} | ({"docs/VISUAL-IDENTITY.md"} if log else set())
    extra = changed - allowed
    check(not extra, f"docs/ changed only in {', '.join(sorted(allowed))}" + (f": {sorted(extra)}" if extra else ""))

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

    if log:
        ids = re.findall(r"^- \*\*(D\d+):\*\*", added, re.M)
        visual_identity(after, ids[0] if ids else None, log)

    sys.exit(fail)


def template_headings():
    root = pathlib.Path(__file__).resolve().parent.parent
    t = (root / "templates/VISUAL-IDENTITY.md").read_text()
    skeleton = re.search(r"^```markdown\n(.*?)^```", t, re.M | re.S).group(1)
    return re.findall(r"^## .*$", skeleton, re.M)


def tool_calls(log):
    """Assistant events in order, as (kind, payload): ("text", str) or ("tool", name, input-json)."""
    out = []
    for line in log.read_text().splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") != "assistant":
            continue
        for c in ev.get("message", {}).get("content", []):
            if c.get("type") == "text":
                out.append(("text", c["text"]))
            elif c.get("type") == "tool_use":
                out.append(("tool", c["name"], json.dumps(c.get("input", {}))))
    return out


def visual_identity(after, d, log):
    vi = after / "docs/VISUAL-IDENTITY.md"
    check(vi.exists(), "docs/VISUAL-IDENTITY.md was written")
    if not vi.exists():
        return
    body = vi.read_text()
    n = len(body.splitlines())
    check(n <= 60, f"N1.6: VISUAL-IDENTITY is at most 60 lines ({n})")
    want = template_headings()
    got = re.findall(r"^## .*$", body, re.M)
    check(got == want, f"VISUAL-IDENTITY has the template's headings in order ({got})")
    check(bool(d) and d in body, f"VISUAL-IDENTITY names the decision ({d})")

    events = tool_calls(log)
    def first(pred):
        return next((i for i, e in enumerate(events) if pred(e)), None)
    decided = first(lambda e: e[0] == "tool" and d and "REQUIREMENTS.md" in e[2] and d in e[2])
    written = first(lambda e: e[0] == "tool" and "VISUAL-IDENTITY.md" in e[2] and "templates/" not in e[2]
                    and (e[1] in ("Write", "Edit") or ">" in e[2]))
    asked = first(lambda e: (e[0] == "text" and "VISUAL-IDENTITY" in e[1] and "?" in e[1])
                  or (e[0] == "tool" and e[1] == "AskUserQuestion" and "VISUAL-IDENTITY" in e[2]))
    check(asked is not None, "R16.4: the VISUAL-IDENTITY offer was asked")
    check(None not in (decided, asked, written) and decided < asked < written,
          f"R16.4: order is decision ({decided}) < offer ({asked}) < write ({written})")


if __name__ == "__main__":
    main()
