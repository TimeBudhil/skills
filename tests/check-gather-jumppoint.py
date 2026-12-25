#!/usr/bin/env python3
"""Fresh-window test for gather-jumppoint (phase 02 task 07: R10.1, N4.1).

Usage: python3 tests/check-gather-jumppoint.py <project-dir> <transcript.jsonl>

<project-dir> is a scratch copy holding docs/ (a git repo, committed before the run).
<transcript.jsonl> is the output of
  claude -p --output-format stream-json --verbose ... "/budhilthijm-skills:gather-jumppoint"
run inside <project-dir>. Exits non-zero if any check fails.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

fails = 0


def check(ok, what):
    global fails
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        fails += 1


def named_ids(text):
    """R-ids the brief names, a range like `R2.1–R2.4` (en dash or hyphen) counting every ID in it."""
    out = set(re.findall(r"R\d+\.\d+", text))
    for g, a, b in re.findall(r"R(\d+)\.(\d+)\s*[–-]\s*R?\1\.(\d+)", text):
        out |= {f"R{g}.{n}" for n in range(int(a), int(b) + 1)}
    return out


def main():
    proj = Path(sys.argv[1]).resolve()
    docs = proj / "docs"
    events = [json.loads(l) for l in Path(sys.argv[2]).read_text().splitlines() if l.strip().startswith("{")]

    tool_uses, result = [], ""
    for e in events:
        if e.get("type") == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    tool_uses.append(c)
        if e.get("type") == "result":
            result = e.get("result", "") or ""
    check(result != "", "run produced a brief")

    # Expected answer, from the docs themselves: the phase JUMPPOINT names, its open tasks, their R-ids.
    jp = (docs / "JUMPPOINT.md").read_text()
    m = re.search(r"\*\*Phase (\d\d): ([^:]+):\*\*", jp)
    check(m is not None, "JUMPPOINT names a phase under Next")
    if not m:
        return
    nn = m.group(1)
    folder = next(p for p in (docs / "phases").glob(f"{nn}-*") if p.is_dir())
    check(re.search(rf"\b(phase|Phase|P) ?0?{int(nn)}\b", result) is not None, f"brief names phase {nn}")
    for task in sorted((folder / "tasks").glob("*.md")):
        t = task.read_text()
        tag = re.search(r"\*\*Status:\*\* `(.)", t).group(1)
        if tag == "✅":
            continue
        tnum = task.name[:2]
        check(re.search(rf"\b{tnum}\b|\b{int(tnum)}\b", result) is not None, f"brief names open task {tnum}")
        for rid in re.findall(r"R\d+\.\d+", re.search(r"\*\*Covers:\*\*(.*)", t).group(1)):
            check(rid in named_ids(result), f"brief names {rid} (task {tnum})")

    # R10.2: every suggested next step (main and alternatives) is listed with its command.
    nxt = re.search(r"^## Next\n(.*?)(?=^## |\Z)", jp, re.M | re.S)
    for line in (nxt.group(1) if nxt else "").splitlines():
        if line.startswith(("- **Next action:**", "  - ")):
            for cmd in re.findall(r"`([^`]+)`", line):
                check(cmd in result, f"brief lists `{cmd}`")

    # Reads: whole-file reads only of JUMPPOINT, the linked phase doc and its task files.
    allowed_whole = {docs / "JUMPPOINT.md", folder / "phase.md"} | set((folder / "tasks").glob("*.md"))
    grep_only = {docs / n for n in ("REQUIREMENTS.md", "PLAN.md")}
    never = {docs / n for n in ("HISTORY.md", "GLOSSARY.md")}
    other_phases = [p for p in (docs / "phases").iterdir() if p.is_dir() and p != folder]
    for tu in tool_uses:
        name, inp = tu["name"], tu.get("input", {})
        if name in ("Write", "Edit", "NotebookEdit"):
            check(False, f"no {name} call ({inp.get('file_path')})")
        elif name == "Read":
            p = Path(inp.get("file_path", "")).resolve()
            check(p in allowed_whole, f"Read only linked files: {p.relative_to(proj) if proj in p.parents else p}")
        elif name in ("Bash", "Grep", "Glob"):
            text = json.dumps(inp)
            for n in never:
                check(n.name not in text, f"{name} never touches {n.name}: {inp}")
            for n in grep_only:
                if n.name in text and name == "Bash":
                    check(re.search(r"\b(grep|sed -n|awk)\b", inp.get("command", "")) is not None,
                          f"Bash reads {n.name} only by grep/sed: {inp.get('command')}")
            for p in other_phases:
                check(p.name not in text, f"{name} stays out of {p.name}: {inp}")

    # No file changes.
    st = subprocess.run(["git", "status", "--porcelain"], cwd=proj, capture_output=True, text=True).stdout
    check(st.strip() == "", f"no file changes after the run ({st.strip() or 'clean'})")


main()
print("ALL PASS" if fails == 0 else f"{fails} FAILED")
sys.exit(1 if fails else 0)
