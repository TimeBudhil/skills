#!/usr/bin/env python3
"""End-to-end checks for the pilot (phase 05 task 05). D20 seam: only the docs a run left.

Usage: check-pilot.py trace <root> [R-id]
       check-pilot.py compare <root-a> <root-b>

trace    - N5.1: `grep -rnw <R-id> docs/` finds its REQUIREMENTS row with a status tag,
           a phase (a PLAN.md or phase.md line) and at least one task file's Covers line.
           Without an R-id, picks the first one a task file covers.
compare  - N2.1 (run consistency; the phase doc calls it N2.3): two runs on the same input
           leave the same docs/ files, the same `#` and `##` headings in each (HISTORY's
           dated entry titles compared by shape only), and the same ID scheme in
           REQUIREMENTS (each prefix with the same shape, `R1.2` vs `R12`). Different
           wording, `###` groups and extra or missing IDs are reported, not failed.
"""
import os
import re
import sys

FAILS = []
TAG = re.compile(r"`(⬜|🟡|🔵|✅)`")
ID_DEF = [("row", re.compile(r"^\| ([A-Z]+\d+(?:\.\d+)?) \|")),
          ("bullet", re.compile(r"^- \*\*([A-Z]+\d+(?:\.\d+)?)[:*]")),
          ("group", re.compile(r"^### ([A-Z]+\d+(?:\.\d+)?)[: ]"))]


def fail(msg):
    print("FAIL:", msg)
    FAILS.append(msg)


def info(msg):
    print("  ", msg)


def doc_files(root):
    docs = os.path.join(root, "docs")
    out = []
    for d, dirs, fs in os.walk(docs):
        dirs.sort()
        out += [os.path.relpath(os.path.join(d, f), docs).replace(os.sep, "/") for f in sorted(fs) if f.endswith(".md")]
    return out


def read(root, rel):
    with open(os.path.join(root, "docs", rel), encoding="utf-8") as f:
        return f.read()


def grep_w(root, word):
    """[(rel, line)] for every line holding `word` as a whole word, like `grep -rnw word docs/`."""
    pat = re.compile(rf"(?<![\w]){re.escape(word)}(?![\w])")
    return [(rel, l) for rel in doc_files(root) for l in read(root, rel).splitlines() if pat.search(l)]


def pick(root):
    for rel in doc_files(root):
        if re.match(r"phases/[^/]+/tasks/", rel):
            m = re.search(r"^\*\*Covers:\*\*(.*)", read(root, rel), re.M)
            ids = re.findall(r"R\d+\.\d+", m.group(1)) if m else []
            if ids:
                return ids[0]
    return None


def trace(root, rid):
    rid = rid or pick(root)
    if not rid:
        fail("no task file covers an R-id, so there is nothing to trace")
        return
    print(f"grep -rnw {rid} docs/")
    hits = grep_w(root, rid)
    for rel, l in hits:
        info(f"docs/{rel}: {l.strip()[:110]}")
    rows = [l for rel, l in hits if rel == "REQUIREMENTS.md" and l.startswith(f"| {rid} |")]
    if not rows:
        fail(f"no REQUIREMENTS row for {rid}")
    elif not TAG.search(rows[0]):
        fail(f"{rid}'s row has no status tag")
    else:
        print(f"PASS: row, status `{TAG.findall(rows[0])[-1]}`")
    phases = sorted({rel for rel, _ in hits if rel == "PLAN.md" or re.match(r"phases/[^/]+/phase\.md$", rel)})
    if phases:
        print(f"PASS: phase in {', '.join(phases)}")
    else:
        fail(f"no phase (PLAN.md or a phase.md) names {rid}")
    tasks = sorted({rel for rel, l in hits if re.match(r"phases/[^/]+/tasks/", rel) and l.startswith("**Covers:**")})
    if tasks:
        for t in tasks:
            st = re.search(r"^\*\*Status:\*\* (`.`[^\n]*)", read(root, t), re.M)
            print(f"PASS: task {t}, status {st.group(1) if st else '(none)'}")
    else:
        fail(f"no task file's Covers line names {rid}")


def headings(text, history=False):
    out, fence = [], False
    for l in text.splitlines():
        if re.match(r"^\s*(```|~~~)", l):
            fence = not fence
        elif not fence and re.match(r"^#{1,2} ", l):
            out.append(re.sub(r"^## \d{4}-\d\d-\d\d: .*", "## YYYY-MM-DD: <entry>", l) if history else l)
    return out


def ids(text):
    """{(where, ID)}: where an ID is defined (table row, bullet, `###` group) and the ID."""
    return {(w, m.group(1)) for l in text.splitlines() for w, p in ID_DEF for m in [p.match(l)] if m}


def scheme(id_set):
    return {f"{w} {re.sub(r'[0-9]+', 'n', i)}" for w, i in id_set}


def compare(a, b):
    fa, fb = doc_files(a), doc_files(b)
    for f in sorted(set(fa) ^ set(fb)):
        fail(f"docs/{f} exists in {'a' if f in fa else 'b'} only")
    for f in sorted(set(fa) & set(fb)):
        hist = f == "HISTORY.md"
        ha, hb = headings(read(a, f), hist), headings(read(b, f), hist)
        if hist:
            ha, hb = list(dict.fromkeys(ha)), list(dict.fromkeys(hb))
        if ha != hb:
            fail(f"docs/{f} headings differ: a {ha} / b {hb}")
    if "REQUIREMENTS.md" in fa and "REQUIREMENTS.md" in fb:
        ia, ib = ids(read(a, "REQUIREMENTS.md")), ids(read(b, "REQUIREMENTS.md"))
        sa, sb = scheme(ia), scheme(ib)
        if sa != sb:
            fail(f"ID scheme differs: a only {sorted(sa - sb)}, b only {sorted(sb - sa)}")
        else:
            print(f"PASS: same ID scheme {sorted(sa)}")
        if ia != ib:
            info(f"IDs in a only: {sorted(i for _, i in ia - ib)}; in b only: {sorted(i for _, i in ib - ia)}")
        else:
            info(f"same {len(ia)} IDs")
    if not FAILS:
        print(f"PASS: same {len(fa)} docs and the same headings in each")


def main(argv):
    if len(argv) >= 2 and argv[0] == "trace":
        trace(argv[1], argv[2] if len(argv) > 2 else None)
    elif len(argv) == 3 and argv[0] == "compare":
        compare(argv[1], argv[2])
    else:
        sys.exit(__doc__)
    print("OK" if not FAILS else f"{len(FAILS)} failure(s)")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
