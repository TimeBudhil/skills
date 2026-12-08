#!/usr/bin/env python3
"""List the live Stretch items of a REQUIREMENTS.md (R15.1). Read-only.

Usage: stretch.py <path/to/REQUIREMENTS.md>

Prints only the `## Stretch` section's live S items, one per line:
  - S1 (line 215): <name>: <text> | Why stretch: <reason>
or `No live Stretch items.` A retired S line (`_Retired ..._`) is skipped.
Exit 2 when the file or its Stretch section is missing. Never writes a file.
"""
import re
import sys

ITEM = re.compile(r"^- \*\*(S\d+)(?::\s*([^*]*?))?\*\*([:.]?)\s*(.*)$")
WHY = re.compile(r"\s*_Why stretch:_\s*(.*)$")


def stretch_items(lines):
    """(S-id, line number, one line, why) for each live S item in the Stretch section."""
    start = next((i for i, l in enumerate(lines) if l.rstrip() == "## Stretch"), None)
    if start is None:
        return None
    items = []
    for i in range(start + 1, len(lines)):
        line = lines[i].rstrip("\n")
        if line.startswith("## "):
            break
        m = ITEM.match(line)
        if not m or "_Retired" in line:
            continue
        sid, name, sep, rest = m.group(1), (m.group(2) or "").strip(), m.group(3), m.group(4)
        w = WHY.search(rest)
        why = w.group(1).strip() if w else ""
        text = (rest[:w.start()] if w else rest).strip()
        if name and text:
            text = (": " if sep == ":" else " ") + text
        items.append((sid, i + 1, name + text if name else text, why))
    return items


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as f:
            lines = f.readlines()
    except OSError as e:
        print(f"stretch: cannot read {argv[1]}: {e.strerror}", file=sys.stderr)
        return 2
    items = stretch_items(lines)
    if items is None:
        print(f"stretch: {argv[1]} has no '## Stretch' section", file=sys.stderr)
        return 2
    if not items:
        print("No live Stretch items.")
        return 0
    for sid, num, head, why in items:
        print(f"- {sid} (line {num}): {head} | Why stretch: {why or '(none given)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
