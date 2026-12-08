#!/usr/bin/env python3
"""Checks one headless merge-docs run on the --nonstandard two-set fixture (phase 06 task 17).

Usage: check-merge-docs.py <fixture> <log> --plugin <plugin-root>

  R19.1  root docs/ holds one standard set (restructure's layout check says `standard`)
         and backend/docs and frontend/docs are gone.
  R19.2  the stray source frontend/docs/design-notes.md was restructured before the merge:
         its Basket term is a GLOSSARY row and its meeting note is quoted in HISTORY, and the
         transcript runs restructure before merge_docs.py.
  R19.5  the merged GLOSSARY has one row per term (no term twice, User once), and the
         User clash was asked in exactly one message.
  D51    the live-phase and JUMPPOINT questions come before any change in the transcript.
Exits 1 if any check fails.
"""
import json
import os
import re
import subprocess
import sys

failed = False


def fail(msg):
    global failed
    failed = True
    print(f"FAIL  {msg}")


def ok(msg):
    print(f"PASS  {msg}")


def check(cond, msg):
    ok(msg) if cond else fail(msg)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def events(log):
    """[(kind, text)] in transcript order: kind is 'text', or a tool name; text is its input."""
    out = []
    for raw in open(log, encoding="utf-8", errors="replace"):
        try:
            ev = json.loads(raw)
        except ValueError:
            continue
        if ev.get("type") != "assistant":
            continue
        for c in ev.get("message", {}).get("content", []) or []:
            if c.get("type") == "text":
                out.append(("text", c.get("text", "")))
            elif c.get("type") == "tool_use":
                out.append((c.get("name", ""), json.dumps(c.get("input", {}), ensure_ascii=False)))
    return out


def is_change(kind, text):
    if kind in ("Write", "Edit", "MultiEdit"):
        return True
    if kind == "Skill" and "restructure" in text:
        return True
    return kind == "Bash" and bool(re.search(r"merge_docs\.py|git (rm|branch -m|mv)|\brm -|>>? ?\S*docs/", text))


def main():
    a = sys.argv[1:]
    fixture, log, plugin = a[0], a[1], a[a.index("--plugin") + 1]
    docs = os.path.join(fixture, "docs")

    # R19.1
    for s in ("backend/docs", "frontend/docs"):
        check(not os.path.exists(os.path.join(fixture, s)), f"R19.1: source {s} is gone")
    lay = subprocess.run([sys.executable, os.path.join(plugin, "skills/restructure/scripts/inventory.py"),
                          "--layout", fixture], capture_output=True, text=True).stdout.split()
    check(lay == ["standard"], f"R19.1: root docs/ is one standard set (layout check: {' '.join(lay)})")
    hist = read(os.path.join(docs, "HISTORY.md")) if os.path.isfile(os.path.join(docs, "HISTORY.md")) else ""
    check(len(re.findall(r"(?m)^## .*merge-docs merged", hist)) == 1, "R19.1: one merge-docs map entry in HISTORY")

    # R19.2
    gloss = read(os.path.join(docs, "GLOSSARY.md")) if os.path.isfile(os.path.join(docs, "GLOSSARY.md")) else ""
    check(re.search(r"(?m)^\| *Basket *\|", gloss) is not None, "R19.2: design-notes' Basket term is a GLOSSARY row")
    check("three login layouts" in hist, "R19.2: design-notes' meeting note is in HISTORY")
    ev = events(log)
    order = [i for i, (k, t) in enumerate(ev) if k == "Skill" and "restructure" in t], \
            [i for i, (k, t) in enumerate(ev) if k == "Bash" and "merge_docs.py" in t]
    check(order[0] and order[1] and order[0][0] < order[1][0], "R19.2: restructure ran before merge_docs.py")

    # R19.5
    terms = [m.strip() for m in re.findall(r"(?m)^\|([^|]+)\|", gloss)
             if m.strip() and m.strip() != "Term" and not set(m.strip()) <= set("-: ")]
    dupes = sorted({t for t in terms if [x.lower() for x in terms].count(t.lower()) > 1})
    check(not dupes, f"R19.5: one row per term in the merged GLOSSARY (twice: {dupes or 'none'})")
    check(sum(1 for t in terms if t.lower() == "user") == 1, "R19.5: User has exactly one row")
    asks = [t for k, t in ev if k in ("text", "AskUserQuestion")
            and "?" in t and re.search(r"\bUser\b", t) and re.search(r"API client", t) and re.search(r"signed in", t)]
    check(len(asks) == 1, f"R19.5: the User clash was asked once ({len(asks)} messages show both meanings)")

    # D51
    first_change = next((i for i, (k, t) in enumerate(ev) if is_change(k, t)), len(ev))
    asked = [i for i, (k, t) in enumerate(ev) if k in ("text", "AskUserQuestion")
             and re.search(r"(?i)live", t) and "JUMPPOINT" in t]
    check(asked and asked[0] < first_change, "D51: live phases and JUMPPOINT asked before any change")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
