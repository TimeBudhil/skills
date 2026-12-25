#!/usr/bin/env python3
"""Checks the brief of a gather-jumppoint run given `phase/01-add` (phase 07 task 07: R10.3, N4.1).

Usage: python3 tests/check-resume-branch.py <stream-json log>
The expected values are the fixture's (tests/make-resume-branch-fixture.sh). Exits non-zero if
any check fails; tests/run-resume-branch.sh checks that the checkout is unchanged.
"""
import json
import re
import sys
from pathlib import Path

events = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines() if l.startswith("{")]
uses = [c for e in events if e.get("type") == "assistant"
        for c in e["message"].get("content", []) if c.get("type") == "tool_use"]
result = next((e for e in reversed(events) if e.get("type") == "result"), {})
text = result.get("result", "") or ""
fails = 0


def check(ok, what):
    global fails
    print(("PASS  " if ok else "FAIL  ") + what)
    fails += not ok


check(bool(text), "the run produced a brief")
check(not result.get("permission_denials"), f"no permission denial {result.get('permission_denials')}")
check(re.search(r"(?i)phase 0?2\b", text) is not None, "names the next phase, 02")
for task, rid in ((r"01\W+print", "R2"), (r"02\W+remove", "R3")):
    check(re.search(rf"(?i){task}", text) is not None, f"names the open task {task[:2]}")
    check(re.search(rf"\b{rid}\b", text) is not None, f"names {rid}")
for cmd in ("implement-phase 02", "amend R2", "grill-requirements"):
    check(f"/budhilthijm-skills:{cmd}" in text, f"lists the step {cmd}")
check("to-phase-doc 01" not in text, "doesn't brief the checked-out JUMPPOINT")
check("phase/01-add" in text, "says which branch the brief came from")
check(re.search(r"(?i)merged or checked out", text) is not None, "says the commands need it merged or checked out")
check(not [u for u in uses if u["name"] in ("Write", "Edit", "NotebookEdit")], "no write tool used")
commands = [u["input"].get("command", "") for u in uses if u["name"] == "Bash"]
check(any("branch_ref.py" in c for c in commands), "resolved the branch with branch_ref.py")
check(not [c for c in commands if re.search(r"\bgit\s+(checkout|switch|fetch|pull|worktree|stash)\b", c)],
      "no checkout, switch or fetch")
print("ALL PASS" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
