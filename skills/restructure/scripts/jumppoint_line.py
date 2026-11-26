#!/usr/bin/env python3
"""Add the JUMPPOINT pointer line to a project's CLAUDE.md, once (R12.4, D15).

Usage: jumppoint_line.py <project-root>

If any line of CLAUDE.md already mentions docs/JUMPPOINT.md, nothing changes
and it prints `already there`. Otherwise the line goes right under the file's
`#` title (or first, if it has none) and it prints `added`. With no CLAUDE.md,
it writes one holding only the line and prints `created`. Nothing else in the
file is touched.
"""
import os
import sys

LINE = "Read `docs/JUMPPOINT.md` first: it says which docs to read and what to do next."


def main(root):
    path = os.path.join(root, "CLAUDE.md")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(LINE + "\n")
        return "created"
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    if any("docs/JUMPPOINT.md" in l for l in lines):
        return "already there"
    if lines and lines[0].startswith("# "):
        rest = lines[1:]
        while rest and not rest[0].strip():
            rest = rest[1:]
        out = [lines[0], "", LINE] + ([""] + rest if rest else [])
    else:
        out = [LINE] + ([""] + lines if lines else [])
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return "added"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(main(sys.argv[1]))
