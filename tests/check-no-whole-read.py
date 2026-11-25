#!/usr/bin/env python3
"""Check a headless run's stream-json transcript never read a doc whole (N1.3).

Usage: check-no-whole-read.py <run.jsonl> [DOC.md]   (default REQUIREMENTS.md)
Fails on a Read of the doc without offset/limit, or a Bash cat/head/less/more of it.
Prints every tool call that touched the doc.
"""
import json
import re
import sys

path = sys.argv[1]
doc = sys.argv[2] if len(sys.argv) > 2 else "REQUIREMENTS.md"
bad, seen = [], []
for line in open(path):
    try:
        ev = json.loads(line)
    except ValueError:
        continue
    if ev.get("type") != "assistant":
        continue
    for part in ev.get("message", {}).get("content", []):
        if part.get("type") != "tool_use":
            continue
        name, inp = part.get("name"), part.get("input", {})
        text = json.dumps(inp)
        if doc not in text:
            continue
        seen.append(f"{name}: {text[:160]}")
        if name == "Read" and not ({"offset", "limit"} & set(inp)):
            bad.append(f"whole Read: {text}")
        if name == "Bash" and re.search(r"\b(cat|less|more)\b[^|;&]*" + re.escape(doc), inp.get("command", "")):
            bad.append(f"whole Bash read: {inp['command']}")
for s in seen:
    print("  ", s)
if not seen:
    bad.append(f"no tool call touched {doc} (did the run happen?)")
if bad:
    for b in bad:
        print("FAIL:", b)
    sys.exit(1)
print(f"PASS: {len(seen)} tool calls touched {doc}, none read it whole")
