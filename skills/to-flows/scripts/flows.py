#!/usr/bin/env python3
"""Flow IDs and the flow-file check for to-flows (R21.1-R21.3, D36, D37). Read-only.

Usage:
  flows.py next <docs>             print the next free flow ID, `F<n>`: one more than the
                                   highest F number in docs/flows/ and docs/HISTORY.md
  flows.py next-step <docs> F<n>   print the next free step of that flow, `F<n>.<m>`,
                                   retired steps counted
  flows.py check <docs>            check every docs/flows/<kind>-<slug>.md against the FLOW
                                   template and docs/flows/INDEX.md against FLOWS-INDEX;
                                   print `ok: <k> flows`, or one `problem:` line each

Exit 0 on success, 1 when check finds a problem, 2 on a refusal (bad arguments, unknown flow).
"""
import glob
import os
import re
import sys

FID = re.compile(r"(?<![A-Za-z0-9])F(\d+)(?:\.\d+)?(?![A-Za-z0-9])")
NAME = re.compile(r"^([a-z]+)-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
HEADINGS = ["Kind", "Trigger", "Steps", "End state"]
TITLE = re.compile(r"^# F(\d+): \S.*$")
UPDATED = re.compile(r"^_Last updated: \d{4}-\d{2}-\d{2}_$")
STEP = re.compile(r"^(\d+)\. \*\*F(\d+)\.(\d+):\*\* (.+)$")
RETIRED = re.compile(r"^_Retired \d{4}-\d{2}-\d{2}\._$")
CITES = re.compile(r"\(((?:[RD]\d+(?:\.\d+)?)(?:, [RD]\d+(?:\.\d+)?)*)\)$")
INDEX_LINE = re.compile(r"^- \*\*F(\d+)\*\* · ([a-z]+) · \[([^\]]+)\]\(([^)]+)\) · \S.*$")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def flow_files(docs):
    return sorted(p for p in glob.glob(os.path.join(docs, "flows", "*.md"))
                  if os.path.basename(p) != "INDEX.md")


def grep_f_numbers(path):
    """The F numbers on a file's lines, read line by line like a grep (N1.2: HISTORY is
    grepped by ID, never loaded whole)."""
    with open(path, encoding="utf-8") as f:
        return [int(n) for line in f if "F" in line for n in FID.findall(line)]


def next_id(docs):
    paths = glob.glob(os.path.join(docs, "flows", "*.md"))
    hist = os.path.join(docs, "HISTORY.md")
    if os.path.exists(hist):
        paths.append(hist)
    nums = [n for p in paths for n in grep_f_numbers(p)]
    return f"F{max(nums, default=0) + 1}"


def sections(text):
    """[(heading, body)] for each `## ` section."""
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def check_flow(path):
    """(F number or None, problems) for one flow file."""
    name = os.path.basename(path)
    problems = []
    file_name = NAME.match(name)
    if not file_name:
        problems.append(f"{name}: file name isn't <kind>-<slug>.md")
    lines = read(path).splitlines()
    title = TITLE.match(lines[0]) if lines else None
    if not title:
        return None, problems + [f"{name}: first line isn't `# F<n>: <Flow name>`"]
    flow = title.group(1)
    if not any(UPDATED.match(l) for l in lines[1:4]):
        problems.append(f"{name}: no `_Last updated: YYYY-MM-DD_` line under the title")
    secs = sections("\n".join(lines))
    if [h for h, _ in secs] != HEADINGS:
        problems.append(f"{name}: headings are {[h for h, _ in secs]}, want {HEADINGS}")
    body = dict(secs)
    kind = body.get("Kind", "").strip()
    if file_name and kind != file_name.group(1):
        problems.append(f"{name}: kind `{kind}` doesn't match the file name's `{file_name.group(1)}`")
    for h in ("Trigger", "End state"):
        if h in body and not body[h].strip():
            problems.append(f"{name}: `## {h}` is empty")
    want = 1
    for line in body.get("Steps", "").strip().splitlines():
        step = STEP.match(line.strip())
        if not step:
            problems.append(f"{name}: step line isn't `<m>. **F<n>.<m>:** <action> (<ids>)`: {line.strip()}")
            continue
        listed, step_flow, step_num, text = step.groups()
        sid = f"F{step_flow}.{step_num}"
        if step_flow != flow or int(step_num) != want or int(listed) != want:
            problems.append(f"{name}: step {sid} out of order, want F{flow}.{want}")
        if not (RETIRED.match(text) or CITES.search(text)):
            problems.append(f"{name}: step {sid} names no R or D id in brackets at the end")
        want += 1
    if want == 1:
        problems.append(f"{name}: no steps")
    return int(flow), problems


def check(docs):
    problems, flows = [], {}
    for path in flow_files(docs):
        n, ps = check_flow(path)
        problems += ps
        if n is None:
            continue
        name = os.path.basename(path)
        if n in flows:
            problems.append(f"F{n} is used by both {flows[n][0]} and {name}")
        else:
            m = NAME.match(name)
            flows[n] = (name, m.group(1) if m else None)
    index = os.path.join(docs, "flows", "INDEX.md")
    if not os.path.exists(index):
        return problems + ["flows/INDEX.md is missing; it is always written"], len(flows)
    text = read(index)
    lines = text.splitlines()
    if not (lines and re.match(r"^# .+: Flows$", lines[0])):
        problems.append("INDEX.md: first line isn't `# <Project name>: Flows`")
    if not any(UPDATED.match(l) for l in lines[1:4]):
        problems.append("INDEX.md: no `_Last updated: YYYY-MM-DD_` line")
    secs = sections(text)
    if [h for h, _ in secs] != ["Flows"]:
        problems.append("INDEX.md: the only heading must be `## Flows`")
    body = [l.strip() for l in dict(secs).get("Flows", "").splitlines() if l.strip()]
    if not flows:
        if body != ["_None._"]:
            problems.append("INDEX.md: with no flows, `## Flows` holds exactly `_None._`")
        return problems, 0
    listed = []
    for line in body:
        m = INDEX_LINE.match(line)
        if not m:
            problems.append(f"INDEX.md: line isn't `- **F<n>** · <kind> · [file](file) · <purpose>`: {line}")
            continue
        n, kind, label, href = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        listed.append(n)
        if n not in flows:
            problems.append(f"INDEX.md: F{n} has no flow file")
        elif (label, href, kind) != (flows[n][0], flows[n][0], flows[n][1]):
            problems.append(f"INDEX.md: F{n}'s line doesn't name {flows[n][0]} and its kind")
    for n in sorted(set(flows) - set(listed)):
        problems.append(f"INDEX.md: F{n} ({flows[n][0]}) has no line")
    if len(listed) != len(set(listed)):
        problems.append("INDEX.md: a flow has more than one line")
    if listed != sorted(listed):
        problems.append("INDEX.md: lines aren't sorted by F-id")
    return problems, len(flows)


def refuse(msg):
    sys.stderr.write(f"refused: {msg}\n")
    sys.exit(2)


def next_step(docs, fid):
    m = re.fullmatch(r"F(\d+)", fid)
    if not m:
        refuse(f"`{fid}` isn't a flow ID like F3")
    for path in flow_files(docs):
        lines = read(path).splitlines()
        if lines and lines[0].startswith(f"# {fid}:"):
            steps = [int(s) for s in re.findall(rf"\*\*{fid}\.(\d+):\*\*", "\n".join(lines))]
            return f"{fid}.{max(steps, default=0) + 1}"
    refuse(f"no flow file in {os.path.join(docs, 'flows')} has the title `# {fid}: ...`")


def main(argv):
    if len(argv) == 2 and argv[0] in ("next", "check"):
        cmd, docs = argv
    elif len(argv) == 3 and argv[0] == "next-step":
        cmd, docs = argv[0], argv[1]
    else:
        sys.stderr.write(__doc__)
        return 2
    if not os.path.isdir(docs):
        refuse(f"{docs} isn't a folder")
    if cmd == "next":
        print(next_id(docs))
    elif cmd == "next-step":
        print(next_step(docs, argv[2]))
    else:
        problems, k = check(docs)
        for p in problems:
            print(f"problem: {p}")
        if problems:
            return 1
        print(f"ok: {k} flows")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
