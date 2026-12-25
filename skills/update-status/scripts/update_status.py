#!/usr/bin/env python3
"""update-status: the only writer of progress marks.

Sets one task's Status line (the claim included), or, with --row, one
requirement row's tag without a task (D64). Stdlib only.
"""
import argparse
import glob
import os
import re
import sys

STATUSES = {
    "ready": ("⬜", "ready"),
    "in-progress": ("🟡", "in progress"),
    "built": ("🔵", "built, not verified"),
    "verified": ("✅", "verified"),
}
ALIASES = {"⬜": "ready", "🟡": "in-progress", "🔵": "built", "✅": "verified",
           "in progress": "in-progress", "done": "verified"}

STATUS_RE = re.compile(r"^\*\*Status:\*\* `(?P<tag>.)` (?P<word>[^(\n]*?)"
                       r"(?: \(branch `(?P<branch>[^`]*)`\))?[ \t]*$", re.M)


def fail(msg):
    print(f"update-status: {msg}", file=sys.stderr)
    sys.exit(1)


def find_task(docs, phase, task):
    hits = glob.glob(os.path.join(docs, "phases", f"{phase}-*", "tasks", f"{task}-*.md"))
    if len(hits) != 1:
        fail(f"expected one task file for phase {phase} task {task}, found {len(hits)}")
    return hits[0]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def status_line(status, branch):
    tag, word = STATUSES[status]
    line = f"**Status:** `{tag}` {word}"
    if branch and status != "ready":
        line += f" (branch `{branch}`)"
    return line


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--docs", default="docs")
    p.add_argument("--phase")
    p.add_argument("--task")
    p.add_argument("--row", help="an R or N child row (R2.3), tagged without a task")
    p.add_argument("--status", required=True)
    p.add_argument("--branch")
    p.add_argument("--force", action="store_true",
                   help="manual fix: override a claim or reopen a finished task")
    a = p.parse_args(argv)
    status = ALIASES.get(a.status, a.status)
    if status not in STATUSES:
        fail(f"unknown status {a.status!r}; use one of {', '.join(STATUSES)}")
    if a.row:
        if a.phase or a.task or a.branch or a.force:
            fail("--row takes only --status: no --phase, --task, --branch or --force")
        return set_one_row(a.docs, a.row, STATUSES[status][0])
    if not (a.phase and a.task):
        fail("give --phase and --task, or --row")
    path = find_task(a.docs, a.phase.zfill(2), a.task.zfill(2))
    text = read(path)
    m = STATUS_RE.search(text)
    if not m:
        fail(f"no **Status:** line in {path}")
    held_by = m["branch"]
    if status == "in-progress":
        if not a.branch:
            fail("a claim (in-progress) needs --branch")
        if m["tag"] == "🟡" and held_by and held_by != a.branch and not a.force:
            fail(f"refused: phase {a.phase} task {a.task} is already claimed by branch "
                 f"`{held_by}` (use --force to take it over, or set it ready to release it)")
        if m["tag"] in ("🔵", "✅") and not a.force:
            fail(f"refused: phase {a.phase} task {a.task} is already `{m['tag']}`; "
                 f"use --force to reopen it")
    new = status_line(status, a.branch or held_by)
    text = text[:m.start()] + new + text[m.end():]
    write(path, text)
    print(f"task {a.phase}/{a.task}: `{m['tag']}` -> `{STATUSES[status][0]}`")
    roll_up_requirements(a.docs, covers(text))
    roll_up_phase(a.docs, a.phase.zfill(2))


# ---- roll-up to PLAN and the phase doc ---------------------------------------

def roll_up_phase(docs, phase):
    tags = [tag for path, tag, _ in all_tasks(docs)
            if os.path.basename(os.path.dirname(os.path.dirname(path))).startswith(f"{phase}-")]
    if not tags:
        return
    tag = roll_up(tags)
    plan = os.path.join(docs, "PLAN.md")
    if os.path.exists(plan):
        row = re.compile(rf"^(\| {phase} \|.*\| )`(.)`( \|)$", re.M)
        text = read(plan)
        m = row.search(text)
        if m and m.group(2) != tag:
            print(f"phase {phase} (PLAN): `{m.group(2)}` -> `{tag}`")
            write(plan, row.sub(lambda m: f"{m.group(1)}`{tag}`{m.group(3)}", text, count=1))
    for doc in glob.glob(os.path.join(docs, "phases", f"{phase}-*", "phase.md")):
        meta = re.compile(r"^(_Written .*status )`(.)`(_)$", re.M)
        text = read(doc)
        m = meta.search(text)
        if m and m.group(2) != tag:
            write(doc, meta.sub(lambda m: f"{m.group(1)}`{tag}`{m.group(3)}", text, count=1))
    if tag == "✅":
        print(f"phase {phase} ready to archive")


# ---- roll-up to REQUIREMENTS -------------------------------------------------

ORDER = ["⬜", "🟡", "🔵", "✅"]  # ready < in progress < built < verified
COVERS_RE = re.compile(r"^\*\*Covers:\*\* (.*)$", re.M)
ID_RE = re.compile(r"\b([RN]\d+(?:\.\d+)?)\b")
ROW_RE = re.compile(r"^(\| (?P<id>[RN]\d+\.\d+) \|.*\| )(?P<cell>`(?P<tag>.)`[^|]*?)( \|)$", re.M)
HEAD_RE = re.compile(r"^(### (?P<id>[RN]\d+): .*?)`(?P<tag>.)`[ \t]*$", re.M)
ANY_ROW_RE = re.compile(r"^\| (?P<id>[RN]\d+\.\d+) \| (?P<text>[^|]*)\|", re.M)


def live_rows(text):
    """Child rows with a Status cell, minus retired ones: a retired row keeps its last
    tag, frozen, and isn't counted in its capability's roll-up (CONVENTIONS § Status tags)."""
    retired = {m["id"] for m in ANY_ROW_RE.finditer(text) if m["text"].strip().startswith("_Retired")}
    return {m["id"]: m["tag"] for m in ROW_RE.finditer(text) if m["id"] not in retired}


def covers(task_text):
    """IDs named on a task's Covers line; bracketed notes are ignored."""
    m = COVERS_RE.search(task_text)
    if not m:
        return set()
    return set(ID_RE.findall(re.sub(r"\([^)]*\)", "", m.group(1))))


def all_tasks(docs):
    for path in sorted(glob.glob(os.path.join(docs, "phases", "*", "tasks", "*.md"))):
        text = read(path)
        m = STATUS_RE.search(text)
        if m:
            yield path, m["tag"], covers(text)


def expand(ids, row_ids):
    """A bare capability id (R8) stands for every child row it has."""
    out = set()
    for i in ids:
        out |= {r for r in row_ids if r.split(".")[0] == i} if "." not in i else {i}
    return out


def roll_up(tags):
    """CONVENTIONS roll-up of a capability (or phase) from its children."""
    tags = list(tags)
    if all(t == "✅" for t in tags):
        return "✅"
    if all(t == "⬜" for t in tags):
        return "⬜"
    if all(t in ("🔵", "✅") for t in tags):
        return "🔵"
    return "🟡"


def roll_up_requirements(docs, task_covers):
    path = os.path.join(docs, "REQUIREMENTS.md")
    if not task_covers or not os.path.exists(path):
        return
    text = read(path)
    rows = live_rows(text)
    untagged = {m["id"] for m in ANY_ROW_RE.finditer(text)} - {m["id"] for m in ROW_RE.finditer(text)}
    for rid in sorted(expand(task_covers, untagged) & untagged):
        print(f"update-status: {rid} has no Status cell; not rolled up", file=sys.stderr)
    touched = expand(task_covers, rows)
    tasks = [(tag, expand(ids, rows)) for _, tag, ids in all_tasks(docs)]
    new_tags = {}
    for rid in touched & rows.keys():
        mine = [tag for tag, ids in tasks if rid in ids]
        if mine:
            new_tags[rid] = min(mine, key=ORDER.index)

    write_tags(path, text, new_tags)


def set_one_row(docs, rid, tag):
    path = os.path.join(docs, "REQUIREMENTS.md")
    if not os.path.exists(path):
        fail(f"refused: no {path}")
    text = read(path)
    rows = live_rows(text)
    if rid not in rows:
        fail(f"refused: {rid} is not a live R or N row with a Status cell (retired, "
             "or not in REQUIREMENTS); nothing written")
    if rows[rid] == tag:
        print(f"{rid}: already `{tag}`")
    write_tags(path, text, {rid: tag})


def write_tags(path, text, new_tags):
    """Set the rows in new_tags and roll up their capability headings."""
    rows = live_rows(text)

    def set_row(m):
        tag = new_tags.get(m["id"]) if m["id"] in rows else None
        if not tag or tag == m["tag"]:
            return m.group(0)
        print(f"{m['id']}: `{m['tag']}` -> `{tag}`")
        return f"{m.group(1)}`{tag}`{m.group(5)}"

    text = ROW_RE.sub(set_row, text)
    rows = live_rows(text)
    caps = {rid.split(".")[0] for rid in new_tags}

    def set_head(m):
        kids = [t for r, t in rows.items() if r.split(".")[0] == m["id"]]
        if m["id"] not in caps or not kids:
            return m.group(0)
        tag = roll_up(kids)
        if tag != m["tag"]:
            print(f"{m['id']}: `{m['tag']}` -> `{tag}`")
        return f"{m.group(1)}`{tag}`"

    write(path, HEAD_RE.sub(set_head, text))


if __name__ == "__main__":
    main()
