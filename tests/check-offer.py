#!/usr/bin/env python3
"""Checks the JUMPPOINT offer protocol (phase 02 task 06: R9.2, N1.4, N6.2).

Test seam D20: run a writing skill on a fixture, then check only what it leaves.

Usage:
  python3 tests/check-offer.py static <plugin-root>
      CONVENTIONS has § Offer protocol; grill-requirements, to-plan and to-tasks end by pointing to it.
  python3 tests/check-offer.py no <jumppoint-before> <jumppoint-after>
      After a "no": JUMPPOINT is byte-identical (or still absent: pass a missing path for both).
  python3 tests/check-offer.py yes <stream-json-transcript> <jumppoint-after>
      After a "yes": update-jumppoint ran in a subagent, the main transcript never touched
      JUMPPOINT itself, the subagent's result is one line, and JUMPPOINT exists.
Exits non-zero if any check fails.
"""
import json
import pathlib
import re
import sys

fail = 0


def check(ok, msg):
    global fail
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fail = 1


def last_step(skill_md):
    """Text of the last `### N.` step under `## Process`."""
    text = skill_md.read_text()
    proc = text.split("## Process", 1)[-1]
    proc = re.split(r"^## ", proc, flags=re.M)[0]
    steps = re.split(r"^### \d+\.", proc, flags=re.M)
    return steps[-1] if len(steps) > 1 else ""


def static(root):
    root = pathlib.Path(root)
    conv = (root / "templates/CONVENTIONS.md").read_text()
    m = re.search(r"^## Offer protocol\n(.*?)(?=^## |\Z)", conv, flags=re.M | re.S)
    check(m is not None, "CONVENTIONS has a `## Offer protocol` section")
    body = m.group(1) if m else ""
    check(re.search(r"update JUMPPOINT now\?", body) is not None, "protocol asks 'update JUMPPOINT now?'")
    check("subagent" in body and "update-jumppoint" in body, "protocol runs update-jumppoint in a subagent")
    check(re.search(r"one[- ]line", body) is not None, "protocol says the subagent returns one line")
    check(re.search(r"\bno\b.*(unchanged|don't touch|never)", body, flags=re.I | re.S) is not None,
          "protocol says a no leaves JUMPPOINT unchanged")
    for skill in ("grill-requirements", "to-plan", "to-tasks"):
        step = last_step(root / f"skills/{skill}/SKILL.md")
        check("§ Offer protocol" in step, f"{skill}'s last step points to CONVENTIONS § Offer protocol")


def no(before, after):
    b, a = pathlib.Path(before), pathlib.Path(after)
    if not b.exists():
        check(not a.exists(), "no JUMPPOINT was created after a no")
    else:
        check(a.exists() and a.read_bytes() == b.read_bytes(), "JUMPPOINT is unchanged after a no")


def report_text(text):
    """The subagent's own report, without the harness frame and trailer (agentId, usage)."""
    if "The report follows:" in text:
        body = text.split("The report follows:", 1)[1]
        lines = [l for l in body.splitlines() if l.startswith("  ") and l.strip()]
        return "\n".join(l.strip() for l in lines)
    return text.split("\nagentId:", 1)[0].strip()


def yes(transcript, after):
    events = [json.loads(l) for l in pathlib.Path(transcript).read_text().splitlines() if l.strip()]
    main = [e for e in events if e.get("parent_tool_use_id") is None]
    # Reading JUMPPOINT first (its read rules) is allowed; writing it, or touching it after the
    # offer, is not.
    agent_ids, touched = set(), []
    for e in main:
        if e.get("type") != "assistant":
            continue
        for c in e["message"].get("content", []):
            if c.get("type") != "tool_use":
                continue
            inp = c.get("input", {})
            if c["name"] in ("Agent", "Task") and "update-jumppoint" in json.dumps(inp):
                agent_ids.add(c["id"])
            elif c["name"] in ("Write", "Edit") and str(inp.get("file_path", "")).endswith("JUMPPOINT.md"):
                touched.append(c["name"])
            elif agent_ids and "JUMPPOINT" in json.dumps(inp):
                touched.append(c["name"] + " after offer")
    check(len(agent_ids) == 1, f"main session started one subagent for update-jumppoint (found {len(agent_ids)})")
    check(not touched, f"main session never wrote JUMPPOINT, nor touched it after the offer ({touched or 'none'})")
    results = []
    for e in main:
        if e.get("type") != "user":
            continue
        for c in e["message"].get("content", []) if isinstance(e["message"].get("content"), list) else []:
            if c.get("type") == "tool_result" and c.get("tool_use_id") in agent_ids:
                content = c.get("content")
                texts = [x.get("text", "") for x in content] if isinstance(content, list) else [content or ""]
                results.append(report_text(texts[0] if texts else ""))
    report = results[0] if results else ""
    check(bool(report) and "\n" not in report, f"subagent's result is one line: {report[:120]!r}")
    check(pathlib.Path(after).exists(), "JUMPPOINT exists after a yes")


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    {"static": static, "no": no, "yes": yes}[mode](*args)
    sys.exit(fail)
