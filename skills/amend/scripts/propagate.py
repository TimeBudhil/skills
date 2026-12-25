#!/usr/bin/env python3
"""amend propagation: find every phase and task that references amended IDs,
flag the started ones stale, list the unstarted ones to update, and check
to-plan's coverage rule.

  propagate.py --docs docs --ids R1.1[,S3,...] [--history "<entry heading>" --flag]

Without --flag it only lists (the blast radius shown before anything moves).
With --flag it first confirms HISTORY has the entry heading, then adds one stale-flag line (CONVENTIONS § Stale flags) to each
started phase doc and each started or claimed task file that references an ID.
Unstarted docs are never written here: the skill updates them.

Output lines:
  update phase NN (unstarted): <where: PLAN, phase doc path>
  update task NN/NN (unstarted): <task path>
  update PLAN Not planned
  stale phase NN (started): <phase doc path>        (list mode)
  stale task NN/NN (claimed): <task path>           (list mode)
  flagged ... / already flagged ...                 (with --flag)
  stale phase NN (started): no phase doc to flag    (tell the user)
  coverage: ok | coverage: <R-id> in no phase | coverage: <R-id> in phases NN, NN
  coverage: retired <R-id> still in unstarted phase NN
A built (`🔵` or `✅`) row in no phase of its own counts under the phase that
lists its capability's other children (D64), and a capability whose live rows are
all built needs no phase: PLAN orders work still to do.

Exit 0 on success, 2 on a refusal (nothing written). Paths are relative to --docs.
"""
import argparse
import glob
import os
import re
import sys

# Cross-skill dependency, the same way in every pack script that needs it: update-status
# owns the status words and tags, the roll-up rule and the doc read/write helpers, so
# this script imports them from that skill's script instead of copying them.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "update-status", "scripts"))
import update_status  # noqa: E402  (update-status owns the status rules)
read, write = update_status.read, update_status.write

# Looser than update_status.STATUS_RE on purpose: that one must match the whole line,
# so a hand-annotated line ("... (branch `x`): one check unverified") would read as
# unstarted here. Only the tag matters for started-or-not.
STATUS_RE = re.compile(r"^\*\*Status:\*\* `(?P<tag>.)`", re.M)
META_RE = re.compile(r"^_Written .*status `(?P<tag>.)`_$", re.M)
PLAN_ROW_RE = re.compile(r"^\| (?P<nn>\d\d) \| (?P<name>[^|]*) \| (?P<rids>[^|]*) \|.*\| `(?P<tag>.)` \|$", re.M)


STALE_LINE_RE = re.compile(r"^\*\*Stale:\*\*.*$", re.M)


class Refused(Exception):
    pass


class Ref:
    """A reference to one ID: the ID itself, its parent capability (for a child),
    any of its children (for a capability), or a range that spans it (D1–D4).
    R1.1 never matches R1.10."""

    RANGE = re.compile(r"(?<![A-Za-z0-9.])([A-Z])(\d+)\s*[–-]\s*\1?(\d+)(?!\d|\.\d)")

    def __init__(self, rid):
        if "." in rid:
            parent = rid.split(".")[0]
            alts = [re.escape(rid) + r"(?!\d)", re.escape(parent) + r"(?!\d)(?!\.\d)"]
            self.num = None
        else:
            alts = [re.escape(rid) + r"(?!\d)"]
            self.num = (rid[0], int(rid[1:])) if re.fullmatch(r"[A-Z]\d+", rid) else None
        self.rx = re.compile(r"(?<![A-Za-z0-9.])(?:" + "|".join(alts) + ")")

    def search(self, text):
        text = STALE_LINE_RE.sub("", text)  # a flag quotes IDs; that isn't relying on them
        if self.rx.search(text):
            return True
        if self.num:
            prefix, n = self.num
            return any(m.group(1) == prefix and int(m.group(2)) <= n <= int(m.group(3))
                       for m in self.RANGE.finditer(text))
        return False


def refs(text, pats):
    return any(p.search(text) for p in pats)


# ---- PLAN --------------------------------------------------------------------

def plan_parts(plan_text):
    """{NN: (row line, section text)}, the Phases rows' tags, and the Not planned text."""
    rows = {m["nn"]: m for m in PLAN_ROW_RE.finditer(plan_text)}
    sections, not_planned = {}, ""
    for chunk in re.split(r"(?m)^(?=## )", plan_text):
        m = re.match(r"## (\d\d): ", chunk)
        if m:
            sections[m.group(1)] = chunk
        elif chunk.startswith("## Not planned"):
            not_planned = chunk
    return rows, sections, not_planned


# ---- phases and tasks ----------------------------------------------------------

def phase_dirs(docs):
    out = {}
    for d in sorted(glob.glob(os.path.join(docs, "phases", "[0-9][0-9]-*"))):
        out[os.path.basename(d)[:2]] = d
    return out


def task_files(phase_dir):
    return sorted(glob.glob(os.path.join(phase_dir, "tasks", "[0-9][0-9]-*.md")))


def tag_of(text, rx):
    m = rx.search(text)
    return m["tag"] if m else "⬜"


# ---- stale flags ---------------------------------------------------------------

def flag_line(ids, heading):
    entry = heading[3:] if heading.startswith("## ") else heading
    return (f'**Stale:** {", ".join(ids)} changed, see HISTORY entry "{entry}". '
            "Reconcile this doc with it, then delete this line.")


def add_flag(path, line, entry):
    """Insert line under the title (and a phase doc's meta line). False when this
    entry already flags the file."""
    text = read(path)
    if any(l.startswith("**Stale:**") and f'"{entry}"' in l for l in text.splitlines()):
        return False
    lines = text.split("\n")
    at = 1  # after the title
    nxt = next((i for i in range(1, len(lines)) if lines[i].strip()), None)
    if nxt is not None and lines[nxt].startswith("_Written "):
        at = nxt + 1
    lines[at:at] = ["", line]
    write(path, "\n".join(lines))
    return True


# ---- coverage (to-plan's rule, R4.1) -------------------------------------------

def in_scope(req_text):
    """Live In-Scope capabilities and their live children."""
    parts = req_text.split("\n## In-Scope", 1)
    if len(parts) < 2:
        return {}
    sec = parts[1].split("\n## ", 1)[0]
    caps = {}
    for m in re.finditer(r"^### (R\d+):(.*)$", sec, re.M):
        if "_Retired" not in m.group(2):
            caps[m.group(1)] = []
    for m in re.finditer(r"^\| (R\d+)\.(\d+) \| ([^|]*)\|", sec, re.M):
        if m.group(1) in caps and not m.group(3).strip().startswith("_Retired"):
            caps[m.group(1)].append(f"{m.group(1)}.{m.group(2)}")
    return caps


def retired_rids(req_text):
    out = set(re.findall(r"^\| (R\d+\.\d+) \| _Retired", req_text, re.M))
    out |= set(re.findall(r"^### (R\d+): _Retired", req_text, re.M))
    return out


def coverage(req_text, rows):
    caps = in_scope(req_text)
    where = {}
    for nn, m in rows.items():
        for rid in re.findall(r"R\d+(?:\.\d+)?", m["rids"]):
            where.setdefault(rid, []).append(nn)
    problems = []
    tags = update_status.live_rows(req_text)

    def place(rid, nns):
        if not nns:
            problems.append(f"coverage: {rid} in no phase")
        elif len(nns) > 1:
            problems.append(f"coverage: {rid} in phases {', '.join(nns)}")

    for cap, kids in caps.items():
        whole = where.get(cap, [])
        unplaced = not whole and not any(where.get(k) for k in kids)
        if unplaced and kids and all(tags.get(k) in ("🔵", "✅") for k in kids):
            continue  # fully built: nothing left to order
        if whole or unplaced:
            place(cap, whole + sorted({nn for k in kids for nn in where.get(k, [])}))
        else:
            for k in kids:
                if where.get(k) or tags.get(k) not in ("🔵", "✅"):
                    place(k, where.get(k, []))
    for rid in sorted(retired_rids(req_text)):
        for nn in where.get(rid, []):
            if rows[nn]["tag"] == "⬜":
                problems.append(f"coverage: retired {rid} still in unstarted phase {nn}")
    return problems or ["coverage: ok"]


# ---- main ------------------------------------------------------------------------

def run(docs, ids, heading, do_flag):
    pats = [Ref(i) for i in ids]
    rel = lambda p: os.path.relpath(p, docs)
    plan_path = os.path.join(docs, "PLAN.md")
    plan_text = read(plan_path) if os.path.isfile(plan_path) else ""
    rows, sections, not_planned = plan_parts(plan_text)
    dirs = phase_dirs(docs)
    out = []

    def stale(kind, label, path):
        if not do_flag:
            out.append(f"stale {kind} ({label}): {rel(path)}")
            return
        entry = heading[3:] if heading.startswith("## ") else heading
        mine = [i for i, p in zip(ids, pats) if p.search(read(path))] or ids
        done = add_flag(path, flag_line(mine, heading), entry)
        out.append(f"{'flagged' if done else 'already flagged'} {kind} ({label}): {rel(path)}")

    for nn in sorted(set(rows) | set(dirs)):
        d = dirs.get(nn)
        phase_md = os.path.join(d, "phase.md") if d else None
        phase_text = read(phase_md) if phase_md and os.path.isfile(phase_md) else None
        tasks = [(t, read(t)) for t in task_files(d)] if d else []
        tags = [tag_of(text, STATUS_RE) for _, text in tasks]
        if nn in rows:
            tags.append(rows[nn]["tag"])
        if phase_text is not None:
            tags.append(tag_of(phase_text, META_RE))
        started = any(t != "⬜" for t in tags)

        in_plan = nn in rows and refs(rows[nn].group(0) + sections.get(nn, ""), pats)
        in_doc = phase_text is not None and refs(phase_text, pats)
        if started and (in_plan or in_doc):
            if phase_text is not None:
                stale(f"phase {nn}", "started", phase_md)
            else:
                out.append(f"stale phase {nn} (started): no phase doc to flag")
        elif in_plan or in_doc:
            where = (["PLAN"] if in_plan else []) + ([rel(phase_md)] if in_doc else [])
            out.append(f"update phase {nn} (unstarted): {', '.join(where)}")
        for t, text in tasks:
            if not refs(text, pats):
                continue
            label = f"task {nn}/{os.path.basename(t)[:2]}"
            if tag_of(text, STATUS_RE) != "⬜":
                stale(label, "claimed", t)
            else:
                out.append(f"update {label} (unstarted): {rel(t)}")
    if refs(not_planned, pats):
        out.append("update PLAN Not planned")
    req_path = os.path.join(docs, "REQUIREMENTS.md")
    if os.path.isfile(req_path):
        out += coverage(read(req_path), rows)
    return out


def entry_written(docs, heading):
    """Refuse unless HISTORY has the heading as a line (scanned line by line, so
    HISTORY never enters the agent's context, N1.2)."""
    want = heading if heading.startswith("## ") else f"## {heading}"
    path = os.path.join(docs, "HISTORY.md")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            if any(line.rstrip("\n") == want for line in f):
                return
    raise Refused(f"HISTORY has no entry headed {want!r}: amend.py's write didn't land, so nothing is flagged")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--docs", default="docs")
    p.add_argument("--ids", required=True, help="comma-separated IDs (old and new, for a move)")
    p.add_argument("--history", help="the heading amend.py printed after `history: `")
    p.add_argument("--flag", action="store_true", help="write stale flags to started docs")
    a = p.parse_args(argv)
    ids = [i.strip() for i in a.ids.split(",") if i.strip()]
    try:
        if not ids:
            raise Refused("no IDs given")
        if a.flag and not (a.history and a.history.strip()):
            raise Refused("--flag needs --history: the heading amend.py printed, so the flag can point at it")
        if a.flag:
            entry_written(a.docs, a.history.strip())
        lines = run(a.docs, ids, (a.history or "").strip(), a.flag)
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
