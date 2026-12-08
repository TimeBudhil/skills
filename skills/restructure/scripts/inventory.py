#!/usr/bin/env python3
"""List a project's source docs and their sections, for restructure's mapping.

Usage: inventory.py <project-root>
       inventory.py --layout <project-root>

A source doc is any Markdown file in the project except README, CLAUDE.md,
AGENTS.md, LICENSE, CHANGELOG and CONTRIBUTING files, and files under dot
folders or dependency and build folders. A section is one `##` heading and
everything under it (its `###` and deeper go with it); text before a file's
first `##`, other than its `#` title, is the section `(intro)`.

Prints one line per section, files sorted by path, sections in file order:
    <path>:<line> § <heading>

With --layout, says whether the project is already in the standard set (a
re-run): prints `standard` when docs/REQUIREMENTS.md, docs/GLOSSARY.md,
docs/HISTORY.md and docs/flows/INDEX.md exist and every source doc is a standard doc, under
docs/phases/ or a flow file under docs/flows/; else `not standard`, then one `missing: <path>` or
`outside: <path>` line per reason.
"""
import os
import re
import sys

SKIP_DIRS = {"node_modules", "vendor", "venv", "dist", "build", "target", "__pycache__"}
SKIP_FILES = re.compile(r"^(README|CLAUDE|AGENTS|LICENSE|CHANGELOG|CONTRIBUTING)(\.[A-Za-z]+)?$", re.I)
FENCE = re.compile(r"^\s*(```|~~~)")


def source_docs(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if not x.startswith(".") and x not in SKIP_DIRS)
        for f in files:
            if f.lower().endswith(".md") and not SKIP_FILES.match(f):
                yield os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")


def sections(text):
    """(line, heading) pairs; line is 1-based."""
    out, fence, intro = [], False, None
    for i, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            fence = not fence
        if not fence and line.startswith("## "):
            out.append((i, line[3:].strip()))
        elif not out and intro is None and line.strip() and not line.startswith("# "):
            intro = i
    if intro is not None:
        out.insert(0, (intro, "(intro)"))
    return out


STANDARD = ("REQUIREMENTS.md", "GLOSSARY.md", "HISTORY.md", "PLAN.md", "JUMPPOINT.md")
REQUIRED = ("REQUIREMENTS.md", "GLOSSARY.md", "HISTORY.md", "flows/INDEX.md")  # INDEX always written (R21.2)
PHASE_FILE = re.compile(r"^docs/phases/\d\d-[a-z0-9]+(-[a-z0-9]+)*/(phase\.md|tasks/\d\d-[a-z0-9]+(-[a-z0-9]+)*\.md)$")
# CONVENTIONS § Layout (D36): a flow file is `<kind>-<slug>.md`, the same NAME as to-flows' flows.py.
FLOW_FILE = re.compile(r"^docs/flows/(INDEX|[a-z]+-[a-z0-9]+(-[a-z0-9]+)*)\.md$")


def layout(root):
    reasons = [f"missing: docs/{d}" for d in REQUIRED if not os.path.isfile(os.path.join(root, "docs", d))]
    reasons += [f"outside: {p}" for p in sorted(source_docs(root))
                if p not in {f"docs/{d}" for d in STANDARD} and not PHASE_FILE.match(p) and not FLOW_FILE.match(p)]
    print("\n".join(["not standard"] + reasons) if reasons else "standard")


def main(root):
    for path in sorted(source_docs(root)):
        with open(os.path.join(root, path), encoding="utf-8") as f:
            for line, heading in sections(f.read()):
                print(f"{path}:{line} § {heading}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--layout":
        layout(sys.argv[2])
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit(__doc__)
