#!/usr/bin/env python3
"""Checks update-jumppoint's two-step relay (phase 06 task 06: R9.4, D23, D48).

Test seam D20: run the skill headless on tests/make-jumppoint-relay-fixture.sh, then check only
what it says and leaves.

Usage:
  python3 tests/check-jumppoint-relay.py proposal <run1-stream-json> <docs-dir>
      Run 1 (the subagent's first turn): its reply states a proposal on a
      `AI-generated suggested next steps:` line then 3–4 numbered steps with commands, the first naming
      to-phase-doc, and no JUMPPOINT was written.
  python3 tests/check-jumppoint-relay.py written <docs-dir> <answer-word> <proposal-word>
      Run 2 (after the answer is sent back): JUMPPOINT exists, its Next action holds the
      answer, not the proposal, and tests/check-jumppoint.py passes on it.
Exits non-zero if any check fails.
"""
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
fail = 0


def check(ok, msg):
    global fail
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fail = 1


def proposal(log, docs):
    events = [json.loads(l) for l in pathlib.Path(log).read_text().splitlines() if l.startswith("{")]
    result = [e for e in events if e.get("type") == "result"]
    text = result[-1].get("result", "") if result else ""
    check("AI-generated suggested next steps:" in text, "the first reply states its proposals")
    steps = re.findall(r"^\s*\d\. .*$", text, re.M)
    check(3 <= len(steps) <= 4, f"3–4 proposed steps ({len(steps)})")
    check(all(re.search(r"`[^`]+`", s) for s in steps), "each proposed step has a command")
    check(bool(steps) and "to-phase-doc" in steps[0],
          "the first follows the state rule (no phase doc -> to-phase-doc)")
    check(not (pathlib.Path(docs) / "JUMPPOINT.md").exists(), "no JUMPPOINT was written before the answer")
    writes = [b for e in events if e.get("type") == "assistant"
              for b in e.get("message", {}).get("content", [])
              if b.get("type") == "tool_use" and b.get("name") in ("Write", "Edit")
              and "JUMPPOINT" in json.dumps(b.get("input", {}))]
    check(not writes, "run 1 made no Write or Edit call on JUMPPOINT")


def written(docs, answer, prop):
    jp = pathlib.Path(docs) / "JUMPPOINT.md"
    check(jp.is_file(), "JUMPPOINT.md exists after the answer")
    if not jp.is_file():
        return
    text = jp.read_text()
    m = re.search(r"^- \*\*Next action:\*\*(.*)$", text, re.M)
    action = m.group(1) if m else ""
    check(answer.lower() in action.lower(), f"Next action holds the answer ({answer!r}): {action.strip()!r}")
    check(prop.lower() not in action.lower(), f"Next action doesn't hold the proposal ({prop!r})")
    r = subprocess.run([sys.executable, str(HERE / "check-jumppoint.py"), str(docs)], capture_output=True, text=True)
    print(r.stdout.rstrip())
    check(r.returncode == 0, "tests/check-jumppoint.py passes (N1.1, R9.1)")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "proposal":
        proposal(sys.argv[2], sys.argv[3])
    elif mode == "written":
        written(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit(f"unknown mode {mode}")
    print("ALL PASS" if not fail else "FAILED")
    sys.exit(fail)
