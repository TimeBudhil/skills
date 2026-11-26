#!/usr/bin/env python3
"""Check what a restructure run left (phase 05 task 03, R12.1). D20 seam: only the docs.

Usage: check-restructure.py <before-copy> <after-root> [--templates DIR] [--sources PATH ...]

<before-copy> is a copy of the project taken before the run. Sources default to
every Markdown file in it except README and CLAUDE.md files and dot folders.

Checks:
  mapping   - docs/HISTORY.md has one "Restructured" entry; every source section
              (each `##`, plus the text before the first one) is on exactly one
              Placed or Archived line in it; a placed target exists in docs/; an
              archived section's text is quoted in full under its line
  layout    - docs/ holds only the standard set (R2.2); REQUIREMENTS, GLOSSARY and
              HISTORY exist; each doc's headings are its template's; no source doc
              is left outside it
  docs only - every file that isn't a source is byte-identical; no file is added
              outside docs/
"""
import argparse
import os
import re
import sys

FAILS = []


def fail(msg):
    print("FAIL:", msg)
    FAILS.append(msg)


def ok(msg):
    print("PASS:", msg)


def files(root):
    out = set()
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in fs:
            out.add(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    return out


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def sections(text):
    """{heading: [body lines]}; the text before the first `##` (minus the title) is '(intro)'."""
    out, cur, fence = {}, "(intro)", False
    out[cur] = []
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        if not fence and line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif not (cur == "(intro)" and line.startswith("# ")):
            out[cur].append(line)
    if not any(l.strip() for l in out["(intro)"]):
        del out["(intro)"]
    return out


def skeleton_h2(templates, name):
    m = re.search(r"```markdown\n(.*?)\n```", read(os.path.join(templates, name)), re.S)
    return [l for l in m.group(1).splitlines() if l.startswith("## ")]


STANDARD = {"REQUIREMENTS.md", "PLAN.md", "GLOSSARY.md", "HISTORY.md", "JUMPPOINT.md"}
PHASE_FILE = re.compile(r"^phases/\d\d-[a-z0-9]+(-[a-z0-9]+)*/(phase\.md|tasks/\d\d-[a-z0-9]+(-[a-z0-9]+)*\.md)$")


def check_layout(after, templates, sources):
    docs = os.path.join(after, "docs")
    present = {p[len("docs/"):] for p in files(after) if p.startswith("docs/")}
    for p in sorted(present):
        if p not in STANDARD and not PHASE_FILE.match(p):
            fail(f"docs/{p} is not in the standard layout")
    for need in ("REQUIREMENTS.md", "GLOSSARY.md", "HISTORY.md"):
        if need not in present:
            fail(f"docs/{need} missing")
    for s in sources:
        if os.path.exists(os.path.join(after, s)) and not (s.startswith("docs/") and s[5:] in present
                                                           and (s[5:] in STANDARD or PHASE_FILE.match(s[5:]))):
            fail(f"source doc {s} left in place")

    def h(name):
        return [l for l in read(os.path.join(docs, name)).splitlines() if l.startswith("## ")]

    if "REQUIREMENTS.md" in present:
        want = skeleton_h2(templates, "REQUIREMENTS.md")
        if h("REQUIREMENTS.md") != want:
            fail(f"REQUIREMENTS.md headings {h('REQUIREMENTS.md')} != template {want}")
        if not re.match(r"^# .+: Requirements$", read(os.path.join(docs, "REQUIREMENTS.md")).splitlines()[0]):
            fail("REQUIREMENTS.md title is not '# <Project>: Requirements'")
    if "GLOSSARY.md" in present:
        g = read(os.path.join(docs, "GLOSSARY.md"))
        if h("GLOSSARY.md") != skeleton_h2(templates, "GLOSSARY.md") or "| Term | Meaning | Avoid |" not in g:
            fail("GLOSSARY.md headings or table header differ from the template")
    if "HISTORY.md" in present:
        lines = read(os.path.join(docs, "HISTORY.md")).splitlines()
        if not re.match(r"^# .+: History$", lines[0]) or \
                "Append-only, newest at bottom. Not read by default; grep by ID." not in lines[:4]:
            fail("HISTORY.md title or preamble differs from the template")
        for l in h("HISTORY.md"):
            if not re.match(r"^## \d{4}-\d\d-\d\d: .+", l):
                fail(f"HISTORY.md heading {l!r} is not '## YYYY-MM-DD: ...'")
    if "PLAN.md" in present:
        ph = h("PLAN.md")
        if not ph or ph[0] != "## Phases" or ph[-1] != "## Not planned" or \
                any(not re.match(r"^## \d\d: .+", l) for l in ph[1:-1]):
            fail(f"PLAN.md headings {ph} differ from the template")
    if "JUMPPOINT.md" in present and h("JUMPPOINT.md") != skeleton_h2(templates, "JUMPPOINT.md"):
        fail("JUMPPOINT.md headings differ from the template")


MAP_LINE = re.compile(r"^- \*\*(Placed|Archived):\*\* `([^`]+)` § (.+) → (.+)$")


def check_mapping(before, after, sources):
    hist_p = os.path.join(after, "docs", "HISTORY.md")
    if not os.path.exists(hist_p):
        fail("no docs/HISTORY.md, so no mapping")
        return
    hist = read(hist_p)
    entries = re.findall(r"^## \d{4}-\d\d-\d\d: Restructured .*?(?=^## |\Z)", hist, re.M | re.S)
    if len(entries) != 1:
        fail(f"HISTORY has {len(entries)} 'Restructured' entries, want 1")
        if not entries:
            return
    lines = entries[-1].splitlines()
    seen = {}
    for i, line in enumerate(lines):
        m = MAP_LINE.match(line)
        if not m:
            continue
        kind, path, head, target = m.groups()
        key = f"{path} § {head}"
        seen.setdefault(key, []).append((kind, target, i))
    want = {}
    for s in sources:
        for head, body in sections(read(os.path.join(before, s))).items():
            want[f"{s} § {head}"] = body
    for key, body in want.items():
        got = seen.get(key, [])
        if not got:
            fail(f"{key} is not in the mapping")
            continue
        if len(got) > 1:
            fail(f"{key} mapped {len(got)} times")
        kind, target, i = got[0]
        if kind == "Placed":
            for t in target.split("; "):
                doc = t.split(" § ")[0].strip()
                if not os.path.exists(os.path.join(after, "docs", doc)):
                    fail(f"{key} placed in {doc}, which doesn't exist")
        else:
            quoted = []
            for l in lines[i + 1:]:
                if not re.match(r"^\s*>", l):
                    break
                quoted.append(re.sub(r"^\s*> ?", "", l))
            for b in body:
                if b.strip() and b.rstrip() not in [q.rstrip() for q in quoted]:
                    fail(f"{key} archived without its line: {b.strip()}")
    for key in seen:
        if key not in want:
            fail(f"mapping names {key}, which isn't a source section")
    if not FAILS:
        ok(f"all {len(want)} source sections placed or archived exactly once")


def check_docs_only(before, after, sources):
    b, a = files(before), files(after)
    bad = 0
    for p in sorted(b - set(sources)):
        if p not in a:
            fail(f"{p} was removed"); bad += 1
        elif open(os.path.join(before, p), "rb").read() != open(os.path.join(after, p), "rb").read():
            fail(f"{p} changed"); bad += 1
    for p in sorted(a - b):
        if not p.startswith("docs/"):
            fail(f"{p} added outside docs/"); bad += 1
    if not bad:
        ok(f"no file other than the {len(sources)} source docs changed; nothing added outside docs/")


def default_sources(before):
    skip = re.compile(r"^(README|CLAUDE)\.md$", re.I)
    return sorted(p for p in files(before) if p.endswith(".md") and not skip.match(os.path.basename(p))
                  and not any(part.startswith(".") for part in p.split("/")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--templates", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates"))
    ap.add_argument("--sources", nargs="*")
    a = ap.parse_args()
    sources = a.sources if a.sources else default_sources(a.before)
    print("sources:", ", ".join(sources))
    check_mapping(a.before, a.after, sources)
    n = len(FAILS)
    check_layout(a.after, a.templates, sources)
    if len(FAILS) == n:
        ok("docs/ matches the standard layout")
    check_docs_only(a.before, a.after, sources)
    print("OK" if not FAILS else f"{len(FAILS)} failure(s)")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
