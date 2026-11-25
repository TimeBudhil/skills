#!/usr/bin/env python3
"""Checks a docs/JUMPPOINT.md left by update-jumppoint (phase 02 task 05: R9.1, N1.1).

Usage: python3 tests/check-jumppoint.py <docs-dir>
Run on a scratch copy of a project's docs/, never on the real one after a skill run.
Exits non-zero if any check fails.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATE = REPO / "templates" / "JUMPPOINT.md"

fails = 0


def check(ok, what):
    global fails
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        fails += 1


def slug(heading):
    """GitHub-style anchor for a heading."""
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def anchors(path):
    return {slug(m.group(1)) for m in re.finditer(r"^#+ (.+)$", path.read_text(), re.M)}


def sections(text):
    """Map each ## heading to its body."""
    out, cur = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur:
            out[cur].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def template_skeleton():
    t = TEMPLATE.read_text()
    m = re.search(r"## Skeleton\n\n```markdown\n(.*?)\n```\s*$", t, re.S)
    return m.group(1)


def plan_phases(docs):
    """Rows of the PLAN Phases table: (NN, name, rids, blocked_by, tag)."""
    rows = []
    for line in (docs / "PLAN.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and re.fullmatch(r"\d\d", cells[0]):
            rows.append((cells[0], cells[1], cells[2], cells[4], cells[5]))
    return rows


def expected_next(rows):
    done = {r[0] for r in rows if "✅" in r[4]}
    for nn, name, rids, blocked, tag in rows:
        if nn in done:
            continue
        blockers = re.findall(r"\d\d", blocked)
        if all(b in done for b in blockers):
            return nn, name, rids
    return None


def main():
    docs = Path(sys.argv[1]).resolve()
    jp = docs / "JUMPPOINT.md"
    check(jp.is_file(), "JUMPPOINT.md exists")
    if not jp.is_file():
        return
    text = jp.read_text()
    lines = text.splitlines()

    # N1.1
    check(len(lines) <= 100, f"within 100 lines ({len(lines)})")

    # Headings: exactly the template's, in order (the four R9.1 sections plus Next).
    skel = template_skeleton()
    want = re.findall(r"^## (.+)$", skel, re.M)
    got = re.findall(r"^## (.+)$", text, re.M)
    check(got == want, f"## headings are the template's, in order: {got}")
    sec = sections(text)

    # Every relative link resolves (file, and heading anchor when given).
    links = re.findall(r"\]\(([^)\s]+)\)", text)
    check(len(links) > 0, f"has links ({len(links)})")
    for href in links:
        if re.match(r"[a-z]+:", href):
            continue
        path, _, anchor = href.partition("#")
        target = (docs / path) if path else jp
        ok = target.exists()
        if ok and anchor and target.is_file():
            ok = anchor in anchors(target)
        check(ok, f"link resolves: {href}")

    # Next: names the right phase, its PLAN section, its phase doc and its R-ids.
    nxt = sec.get("Next", "")
    exp = expected_next(plan_phases(docs))
    check(exp is not None, "PLAN has a next phase")
    if exp:
        nn, name, rids = exp
        check(f"Phase {nn}" in nxt, f"Next names phase {nn} ({name})")
        check(f"(PLAN.md#{nn}-" in nxt, f"Next links PLAN § {nn}")
        folder = [p for p in (docs / "phases").glob(f"{nn}-*") if p.is_dir()]
        if folder:
            check(f"(phases/{folder[0].name}/phase.md)" in nxt, f"Next links phases/{folder[0].name}/phase.md")
        for rid in re.findall(r"R\d+", rids):
            check(re.search(rf"\b{rid}\b", nxt) is not None, f"Next names {rid}")
        check("**Next action:**" in nxt, "Next has a Next action")
        if folder:
            # Frontier tasks: ready tasks whose blockers are all verified must be linked.
            tdir = folder[0] / "tasks"
            for task in sorted(tdir.glob("*.md")) if tdir.is_dir() else []:
                t = task.read_text()
                status = re.search(r"\*\*Status:\*\* `(.)", t)
                blocked = re.search(r"\*\*Blocked by:\*\* (.*)", t)
                if not status or status.group(1) != "⬜":
                    continue
                blockers = re.findall(r"\b\d\d\b", blocked.group(1) if blocked else "")
                ok_blockers = True
                for b in blockers:
                    bt = list(tdir.glob(f"{b}-*.md"))
                    if not bt or "`✅`" not in re.search(r"\*\*Status:\*\*.*", bt[0].read_text()).group(0):
                        ok_blockers = False
                if ok_blockers:
                    rel = f"phases/{folder[0].name}/tasks/{task.name}"
                    check(rel in nxt, f"Next action links frontier task {task.name}")

    # Open questions: lists O-ids, or says none in one line when REQUIREMENTS has none.
    req = (docs / "REQUIREMENTS.md").read_text()
    oq = re.search(r"^## Open Questions\n(.*?)(?=^## |\Z)", req, re.M | re.S)
    o_ids = re.findall(r"\*\*(O\d+)", oq.group(1)) if oq else []
    body = sec.get("Open questions", "").strip()
    if o_ids:
        check(all(o in body or "None" in body for o in o_ids) and body != "", "Open questions lists blocking O-ids or none")
    else:
        check(body.lower().startswith("none") and len(body.splitlines()) == 1, "Open questions says none in one line")

    # Read rules and Update rules come from the template (generated from CONVENTIONS), not invented.
    tsec = sections(skel)
    for name in ("Read rules", "Update rules"):
        want_labels = re.findall(r"^- \*\*([^*]+)\*\*|^\| ([^|]+) \|", tsec[name], re.M)
        got_body = sec.get(name, "")
        for a, b in want_labels:
            label = (a or b).strip()
            if label in ("When this happens", "---"):
                continue
            check(label in got_body, f"{name} has rule: {label}")

    # The docs: one row per standard doc plus the phases folder.
    tdocs = sec.get("The docs", "")
    for d in ("JUMPPOINT.md", "REQUIREMENTS.md", "PLAN.md", "GLOSSARY.md", "HISTORY.md", "phases/NN-slug/"):
        check(d in tdocs, f"The docs lists {d}")


main()
print("ALL PASS" if fails == 0 else f"{fails} FAILED")
sys.exit(1 if fails else 0)
