#!/usr/bin/env python3
"""Checks what a headless grill-requirements run leaves (phase 06 task 04: R3.5, R21.2, R21.4).

Test seam D20: run the skill on a throwaway project, then check only the docs and transcript.

Usage:
  python3 tests/check-grill-merge-flows.py merge <docs>
      REQUIREMENTS holds exactly one merge-mode decision in the fixed wording (D49).
  python3 tests/check-grill-merge-flows.py flows <run.log> <docs> <n> <plugin-root>
      docs/flows holds n flow files and INDEX lines, to-flows' check passes, one subagent ran
      to-flows, its result is one line, and the main session never read a flow file.
  python3 tests/check-grill-merge-flows.py none <docs>
      docs/flows/INDEX.md exists and its `## Flows` section is exactly `_None._`; no flow files.
  python3 tests/check-grill-merge-flows.py rerun <run.log> <docs>
      The main session asked nothing about merge mode, and there is still one merge-mode decision.
Exits non-zero if any check fails.
"""
import json
import pathlib
import re
import subprocess
import sys

fail = 0
MODE_LINE = re.compile(r"^- \*\*D\d+:\*\* Merge mode: (by hand|push \+ PR|push \+ watch CI \+ merge)$", re.M)
QUESTION = re.compile(r"(?i)reach(es)? main|merge mode|push \+ PR")


def check(ok, msg):
    global fail
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fail = 1


def events(log):
    out = []
    for line in pathlib.Path(log).read_text().splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def main_tool_uses(evs):
    for e in evs:
        if e.get("type") == "assistant" and e.get("parent_tool_use_id") is None:
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    yield c


def report_text(text):
    """The subagent's own report, without the harness frame and trailer (as check-offer.py)."""
    if "The report follows:" in text:
        body = text.split("The report follows:", 1)[1]
        lines = [l for l in body.splitlines() if l.startswith("  ") and l.strip()]
        return "\n".join(l.strip() for l in lines)
    return text.split("\nagentId:", 1)[0].strip()


def merge(docs):
    req = (pathlib.Path(docs) / "REQUIREMENTS.md").read_text()
    lines = MODE_LINE.findall(req)
    check(len(lines) == 1, f"exactly one merge-mode decision line in the fixed wording (found {len(lines)}: {lines})")
    check(req.count("Merge mode:") == 1, f"`Merge mode:` appears once in REQUIREMENTS (found {req.count('Merge mode:')})")


def flow_files(docs):
    d = pathlib.Path(docs) / "flows"
    return sorted(p for p in d.glob("*.md") if p.name != "INDEX.md")


def flows(log, docs, n, root):
    n = int(n)
    files = flow_files(docs)
    check(len(files) == n, f"{n} flow file(s) under docs/flows ({[p.name for p in files]})")
    index = (pathlib.Path(docs) / "flows/INDEX.md").read_text()
    entries = re.findall(r"^- \*\*F\d+\*\*", index, re.M)
    check(len(entries) == n, f"INDEX.md has {n} flow line(s) (found {len(entries)})")
    r = subprocess.run([sys.executable, f"{root}/skills/to-flows/scripts/flows.py", "check", docs],
                       capture_output=True, text=True)
    check(r.returncode == 0, f"to-flows check: {r.stdout.strip() or r.stderr.strip()}")
    evs = events(log)
    agents, read_flows = set(), []
    for c in main_tool_uses(evs):
        inp = json.dumps(c.get("input", {}))
        if c["name"] in ("Agent", "Task") and "to-flows" in inp:
            agents.add(c["id"])
        elif c["name"] == "Bash" and not re.search(r"\b(cat|head|tail|less|more|grep|sed|awk|ls|find)\b", inp):
            continue  # mkdir, test -f, git: no read
        elif c["name"] in ("Read", "Bash", "Grep", "Glob") and re.search(r"docs/flows/(?!INDEX\.md)[\w-]+\.md|docs/flows/?[\"' *]", inp):
            read_flows.append(c["name"] + ": " + inp[:100])
        elif c["name"] in ("Read", "Bash", "Grep", "Glob") and agents and "docs/flows" in inp:
            read_flows.append(c["name"] + " after the subagent: " + inp[:100])
    check(len(agents) == 1, f"main session started one subagent for to-flows (found {len(agents)})")
    check(not read_flows, f"main session never read a flow file ({read_flows or 'none'})")
    results, launch_outputs = [], set()
    for e in evs:
        if e.get("type") != "user" or e.get("parent_tool_use_id") is not None:
            continue
        content = e["message"].get("content")
        for c in content if isinstance(content, list) else []:
            if c.get("type") == "tool_result" and c.get("tool_use_id") in agents:
                body = c.get("content")
                texts = [x.get("text", "") for x in body] if isinstance(body, list) else [body or ""]
                results.append(report_text(texts[0] if texts else ""))
                launched = re.search(r"output_file: (\S+)", texts[0] if texts else "")
                if launched:
                    launch_outputs.add(launched.group(1))
    # A backgrounded subagent's tool result is only a launch notice; its reply arrives as a
    # task notification, which is all the main session sees of it.
    results = [r for r in results if not r.startswith("Async agent launched")]
    outputs = set(launch_outputs)
    for e in evs:
        if e.get("subtype") == "task_notification" and e.get("tool_use_id") in agents:
            results.append((e.get("summary") or "").strip())
            outputs.add(e.get("output_file", ""))
        if e.get("subtype") == "task_started" and e.get("tool_use_id") in agents and e.get("output_file"):
            outputs.add(e["output_file"])
    peeked = [c["name"] for c in main_tool_uses(evs)
              if c["name"] != "Agent" and any(o and o in json.dumps(c.get("input", {})) for o in outputs)]
    check(not peeked, f"main session never opened the subagent's output file ({peeked or 'none'})")
    report = results[0] if results else ""
    check(bool(report) and "\n" not in report and report.startswith("flows:"),
          f"subagent's result is one `flows:` line: {report[:160]!r}")


def none(docs):
    path = pathlib.Path(docs) / "flows/INDEX.md"
    check(path.exists(), "docs/flows/INDEX.md exists")
    text = path.read_text() if path.exists() else ""
    m = re.search(r"^## Flows\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    check(m is not None and m.group(1).strip() == "_None._", "INDEX.md's `## Flows` section is exactly `_None._`")
    check(not flow_files(docs), "no flow files")


def rerun(log, docs):
    asked = []
    ran = [c for c in main_tool_uses(events(log)) if "REQUIREMENTS" in json.dumps(c.get("input", {}))]
    check(bool(ran), "the re-run got as far as reading REQUIREMENTS (else nothing below is evidence)")
    for c in main_tool_uses(events(log)):
        if c["name"] == "AskUserQuestion" and QUESTION.search(json.dumps(c.get("input", {}))):
            asked.append(json.dumps(c["input"])[:160])
    for e in events(log):
        if e.get("type") == "assistant" and e.get("parent_tool_use_id") is None:
            for c in e["message"].get("content", []):
                if c.get("type") == "text" and re.search(r"(?i)how does it reach main|reach main\?", c["text"]):
                    asked.append(c["text"][:160])
    check(not asked, f"no merge-mode question asked on the re-run ({asked or 'none'})")
    merge(docs)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    {"merge": merge, "flows": flows, "none": none, "rerun": rerun}[mode](*args)
    sys.exit(fail)
