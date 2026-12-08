#!/usr/bin/env python3
"""Check what a restructure run left (phase 05 tasks 03-04, R12.1, R12.2, R12.4). D20 seam: only the docs.

Usage: check-restructure.py <before-copy> <after-root> [--templates DIR] [--sources PATH ...]
           [--active-spec PATH ...] [--done-spec PATH ...] [--unchanged-since DIR] [--log LOG]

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
  docs only - every file that isn't a source or CLAUDE.md is byte-identical; no
              file is added outside docs/
  CLAUDE.md - exactly one line mentions docs/JUMPPOINT.md, and nothing else in the
              file changed (D15, R12.4)
  decisions - each row of a source decisions table (a section whose heading says
              "decision") is a one-line D-id in REQUIREMENTS § Decisions: an ID that
              fits the scheme (D<n>) kept, any other ID on an `ID map` line in the
              entry; each D-id has a HISTORY line holding the row's why (D4)
  glossary  - every term of a source glossary section is a GLOSSARY.md row (X5)
  specs     - each --active-spec is placed in a docs/phases/NN-slug/phase.md that
              PLAN lists; each --done-spec is archived whole
  re-run    - with --unchanged-since DIR (a copy taken after the first run), no
              file under docs/ changed
  log       - with --log (a stream-json transcript), the grill-requirements mode
              question (gap-fill or full) was asked after the last doc write (R12.2)
"""
import json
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


def section_list(text):
    """[(heading, [body lines])] in file order, a repeated heading once per occurrence; the
    text before the first `##` (minus the title) is '(intro)'."""
    out, fence = [("(intro)", [])], False
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        if not fence and line.startswith("## "):
            out.append((line[3:].strip(), []))
        elif not (out[-1][0] == "(intro)" and line.startswith("# ")):
            out[-1][1].append(line)
    if not any(l.strip() for l in out[0][1]):
        out.pop(0)
    return out


def sections(text):
    """{heading: [body lines]}; a repeated heading keeps its bodies joined."""
    out = {}
    for head, body in section_list(text):
        out.setdefault(head, []).extend(body)
    return out


def skeleton_h2(templates, name):
    m = re.search(r"```markdown\n(.*?)\n```", read(os.path.join(templates, name)), re.S)
    return [l for l in m.group(1).splitlines() if l.startswith("## ")]


STANDARD = {"REQUIREMENTS.md", "PLAN.md", "GLOSSARY.md", "HISTORY.md", "JUMPPOINT.md"}
PHASE_FILE = re.compile(r"^phases/\d\d-[a-z0-9]+(-[a-z0-9]+)*/(phase\.md|tasks/\d\d-[a-z0-9]+(-[a-z0-9]+)*\.md)$")
FLOW_FILE = re.compile(r"^flows/(INDEX|[a-z]+-[a-z0-9]+(-[a-z0-9]+)*)\.md$")


def check_layout(after, templates, sources):
    docs = os.path.join(after, "docs")
    present = {p[len("docs/"):] for p in files(after) if p.startswith("docs/")}
    for p in sorted(present):
        if p not in STANDARD and not PHASE_FILE.match(p) and not FLOW_FILE.match(p):
            fail(f"docs/{p} is not in the standard layout")
    for need in ("REQUIREMENTS.md", "GLOSSARY.md", "HISTORY.md", "flows/INDEX.md"):
        if need not in present:
            fail(f"docs/{need} missing")
    for s in sources:
        if os.path.exists(os.path.join(after, s)) and not (s.startswith("docs/") and s[5:] in present
                                                           and (s[5:] in STANDARD or PHASE_FILE.match(s[5:]) or FLOW_FILE.match(s[5:]))):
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
    for p in sorted(present):
        if p.endswith("/phase.md") and PHASE_FILE.match(p) and h(p) != skeleton_h2(templates, "PHASE.md"):
            fail(f"docs/{p}: phase.md headings {h(p)} differ from the PHASE template")
    if "JUMPPOINT.md" in present and h("JUMPPOINT.md") != skeleton_h2(templates, "JUMPPOINT.md"):
        fail("JUMPPOINT.md headings differ from the template")


MAP_LINE = re.compile(r"^- \*\*(Placed|Archived):\*\* `([^`]+)` § (.+) → (.+)$")


def check_mapping(before, after, sources):
    hist_p = os.path.join(after, "docs", "HISTORY.md")
    if not os.path.exists(hist_p):
        fail("no docs/HISTORY.md, so no mapping")
        return {}, ""
    hist = read(hist_p)
    entries = re.findall(r"^## \d{4}-\d\d-\d\d: Restructured .*?(?=^## |\Z)", hist, re.M | re.S)
    if len(entries) != 1:
        fail(f"HISTORY has {len(entries)} 'Restructured' entries, want 1")
        if not entries:
            return {}, ""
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
        for head, body in section_list(read(os.path.join(before, s))):
            want.setdefault(f"{s} § {head}", []).append(body)
    n_sections = sum(len(v) for v in want.values())
    for key, bodies in want.items():
        got = seen.get(key, [])
        if not got:
            fail(f"{key} is not in the mapping")
            continue
        if len(got) != len(bodies):
            fail(f"{key} mapped {len(got)} times" + (f", want {len(bodies)}" if len(bodies) > 1 else ""))
        for (kind, target, i), body in zip(got, bodies):
            check_one(key, kind, target, i, body, lines, after)
    for key in seen:
        if key not in want:
            fail(f"mapping names {key}, which isn't a source section")
    if not FAILS:
        ok(f"all {n_sections} source sections placed or archived exactly once")
    return seen, entries[-1]


def check_one(key, kind, target, i, body, lines, after):
    """One mapping line: a placed target exists; an archived section's text is quoted under it."""
    if kind == "Placed":
        for t in target.split("; "):
            doc = re.sub(r"^docs/", "", re.sub(r"(\.md)\b.*", r"\1", t.split(" § ")[0].strip()))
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


def check_docs_only(before, after, sources):
    b, a = files(before), files(after)
    bad = 0
    for p in sorted(b - set(sources) - {"CLAUDE.md"}):
        if p not in a:
            fail(f"{p} was removed"); bad += 1
        elif open(os.path.join(before, p), "rb").read() != open(os.path.join(after, p), "rb").read():
            fail(f"{p} changed"); bad += 1
    for p in sorted(a - b):
        if not p.startswith("docs/") and p != "CLAUDE.md":
            fail(f"{p} added outside docs/"); bad += 1
    if not bad:
        ok(f"no file other than the {len(sources)} source docs changed; nothing added outside docs/")


def lines_of(path):
    return read(path).splitlines() if os.path.exists(path) else []


def check_claude_md(before, after):
    b, a = lines_of(os.path.join(before, "CLAUDE.md")), lines_of(os.path.join(after, "CLAUDE.md"))
    n = sum("docs/JUMPPOINT.md" in l for l in a)
    bad = 0
    if n != 1:
        fail(f"CLAUDE.md has {n} JUMPPOINT lines, want 1"); bad += 1
    rest = [l for l in a if l.strip() and "docs/JUMPPOINT.md" not in l]
    if rest != [l for l in b if l.strip() and "docs/JUMPPOINT.md" not in l]:
        fail("CLAUDE.md changed beyond the JUMPPOINT line"); bad += 1
    if not bad:
        ok("CLAUDE.md has the JUMPPOINT line exactly once and is otherwise unchanged")


def table_rows(body):
    """[{header: cell}] for the first Markdown table in body."""
    rows = [l for l in body if l.strip().startswith("|")]
    if len(rows) < 2:
        return []
    cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    head = cells(rows[0])
    return [dict(zip(head, cells(r))) for r in rows[2:]]


def col(row, pattern, fallback=None):
    for k, v in row.items():
        if re.search(pattern, k, re.I):
            return v
    return fallback


def doc_section(path, heading):
    return sections(read(path)).get(heading, []) if os.path.exists(path) else []


def check_decisions(before, after, sources, entry):
    req = os.path.join(after, "docs", "REQUIREMENTS.md")
    dec = doc_section(req, "Decisions")
    if any(l.strip().startswith("|") for l in dec):
        fail("REQUIREMENTS § Decisions holds a table, not one-line D-ids")
    kept = {m.group(1) for l in dec for m in [re.match(r"^- \*\*(D\d+):\*\* \S", l)] if m}
    opens = {m.group(1) for l in doc_section(req, "Open Questions") for m in [re.match(r"^- \*\*(O\d+):\*\* \S", l)] if m}
    hist = lines_of(os.path.join(after, "docs", "HISTORY.md"))
    idmap = dict(m.groups() for l in entry.splitlines()
                 for m in [re.match(r"^- \*\*ID map:\*\* `([^`]+)` → ([A-Z]\d+(?:\.\d+)?)", l)] if m)
    n, n0 = 0, len(FAILS)
    for s in sources:
        for head, body in sections(read(os.path.join(before, s))).items():
            if not re.search(r"decision", head, re.I):
                continue
            for row in table_rows(body):
                n += 1
                cell = col(row, r"^(id|#)$", "")
                text = col(row, r"decision", list(row.values())[1] if len(row) > 1 else "")
                why = (col(row, r"why|reason|rationale") or "").strip().rstrip(".")
                for old in [c.strip() for c in cell.split(",")] if cell else [""]:
                    check_decision(old, text, why, kept, dec, opens, idmap, hist, s, head)
    if n and len(FAILS) == n0:
        ok(f"{n} decision rows are one-line D-ids with their why in HISTORY")


def check_decision(old, text, why, kept, dec, opens, idmap, hist, s, head):
    """One ID from a decisions-table row (a cell may hold several, `D4, D6`)."""
    if re.fullmatch(r"O\d+", old):
        # An open decision keeps its O-id as an Open Question (pilot: an "Open decisions" table).
        if old not in opens and old not in idmap:
            fail(f"open decision {old} is not kept in REQUIREMENTS § Open Questions")
        return
    if re.fullmatch(r"D\d+", old):
        did = old
        if did not in kept or did in idmap:
            fail(f"{did} fits the scheme but isn't kept as {did} in REQUIREMENTS § Decisions")
            return
    elif old:
        did = idmap.get(old)
        if not did:
            fail(f"{old} doesn't fit the scheme and has no `ID map` line in the entry")
            return
        if did not in kept:
            fail(f"{old} maps to {did}, which isn't in REQUIREMENTS § Decisions")
            return
    else:
        match = [d for d in kept if any(l.startswith(f"- **{d}:**") and text.rstrip(".").lower() in l.lower()
                                        for l in dec)]
        if not match:
            fail(f"decision {text!r} from {s} § {head} is not a D-id in REQUIREMENTS")
            return
        did = match[0]
    why_lines = [l for l in hist if re.match(rf"^- \*\*{did}[:* ]", l)]
    if not why_lines:
        fail(f"{did} has no line in HISTORY")
    elif why and why.lower() not in why_lines[-1].lower():
        fail(f"{did}'s why {why!r} isn't in its HISTORY line")


def check_glossary(before, after, sources):
    g = lines_of(os.path.join(after, "docs", "GLOSSARY.md"))
    have = {r.get("Term", "").strip().lower() for r in table_rows(g)}
    n, n0 = 0, len(FAILS)
    for s in sources:
        for head, body in sections(read(os.path.join(before, s))).items():
            if not re.search(r"glossary|terms|vocabulary", head, re.I):
                continue
            terms = [list(r.values())[0] for r in table_rows(body)]
            terms += [m.group(1) for l in body for m in [re.match(r"^\s*[-*] \*\*([^*]+)\*\*", l)] if m]
            for t in terms:
                n += 1
                if t.strip().lower() not in have:
                    fail(f"glossary term {t!r} from {s} § {head} is not in GLOSSARY.md")
    if n and len(FAILS) == n0:
        ok(f"{n} glossary terms are GLOSSARY.md rows")


PHASE_TARGET = re.compile(r"phases/(\d\d)-[a-z0-9]+(?:-[a-z0-9]+)*/phase\.md")


def check_specs(before, after, seen, active, done):
    n0 = len(FAILS)
    plan = read(os.path.join(after, "docs", "PLAN.md")) if os.path.exists(os.path.join(after, "docs", "PLAN.md")) else ""
    for spec in active:
        phases = set()
        for head in sections(read(os.path.join(before, spec))):
            got = seen.get(f"{spec} § {head}", [])
            m = [PHASE_TARGET.search(t) for k, t, _ in got if k == "Placed"]
            if not any(m):
                fail(f"active spec {spec} § {head} isn't placed in a docs/phases/NN-slug/phase.md")
            phases |= {x.group(0) for x in m if x}
        for ph in sorted(phases):
            if not os.path.exists(os.path.join(after, "docs", ph)):
                fail(f"active spec {spec} placed in docs/{ph}, which doesn't exist")
            nn = PHASE_TARGET.match(ph).group(1)
            if not re.search(rf"^\| {nn} \|", plan, re.M):
                fail(f"phase {nn} (from active spec {spec}) has no row in PLAN.md's Phases table")
    for spec in done:
        for head in sections(read(os.path.join(before, spec))):
            got = seen.get(f"{spec} § {head}", [])
            if not got or got[0][0] != "Archived":
                fail(f"done spec {spec} § {head} is not archived to HISTORY")
    if (active or done) and len(FAILS) == n0:
        ok(f"{len(active)} active spec(s) in phase folders, {len(done)} done spec(s) archived")


def check_unchanged(snap, after):
    a = {p for p in files(after) if p.startswith("docs/")}
    b = {p for p in files(snap) if p.startswith("docs/")}
    bad = [p for p in sorted(a | b) if p not in a or p not in b or
           open(os.path.join(snap, p), "rb").read() != open(os.path.join(after, p), "rb").read()]
    for p in bad:
        fail(f"{p} changed on the re-run")
    if not bad:
        ok("re-run left docs/ unchanged")


def log_events(path):
    """('write' | 'ask' | 'grill', index) events from a stream-json transcript, in order."""
    out = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        try:
            ev = json.loads(raw)
        except ValueError:
            continue
        if ev.get("type") != "assistant":
            continue
        for c in ev.get("message", {}).get("content", []) or []:
            if c.get("type") == "tool_use":
                name, inp = c.get("name", ""), c.get("input", {})
                blob = json.dumps(inp, ensure_ascii=False)
                if name in ("Write", "Edit", "MultiEdit") and "docs/" in inp.get("file_path", ""):
                    out.append("write")
                elif name == "Bash" and re.search(r"jumppoint_line\.py|>>? ?\S*docs/|git rm", inp.get("command", "")):
                    out.append("write")
                elif name == "Skill" and "grill-requirements" in blob:
                    out.append("grill")
                elif name == "AskUserQuestion" and is_mode_question(blob):
                    out.append("ask")
            elif c.get("type") == "text" and is_mode_question(c.get("text", "")):
                out.append("ask")
    return out


def is_mode_question(text):
    t = text.lower()
    return bool(re.search(r"gap[- ]fill", t)) and "full" in t


def check_log(path):
    ev = log_events(path)
    if "grill" in ev:
        ev = ev[:ev.index("grill")]
    if "ask" not in ev:
        fail("the grill-requirements mode question was not asked")
    elif "write" in ev and max(i for i, e in enumerate(ev) if e == "ask") < max(i for i, e in enumerate(ev) if e == "write"):
        fail("the grill-requirements mode question was not asked after the last doc write")
    else:
        ok("the grill-requirements mode question was asked after the last doc write")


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
    ap.add_argument("--active-spec", nargs="*", default=[])
    ap.add_argument("--done-spec", nargs="*", default=[])
    ap.add_argument("--unchanged-since")
    ap.add_argument("--log")
    a = ap.parse_args()
    sources = a.sources if a.sources else default_sources(a.before)
    print("sources:", ", ".join(sources))
    seen, entry = check_mapping(a.before, a.after, sources)
    n = len(FAILS)
    check_layout(a.after, a.templates, sources)
    if len(FAILS) == n:
        ok("docs/ matches the standard layout")
    check_docs_only(a.before, a.after, sources)
    check_claude_md(a.before, a.after)
    check_decisions(a.before, a.after, sources, entry)
    check_glossary(a.before, a.after, sources)
    check_specs(a.before, a.after, seen, a.active_spec, a.done_spec)
    if a.unchanged_since:
        check_unchanged(a.unchanged_since, a.after)
    if a.log:
        check_log(a.log)
    print("OK" if not FAILS else f"{len(FAILS)} failure(s)")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
