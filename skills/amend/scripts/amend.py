#!/usr/bin/env python3
"""amend: change requirement or decision text in place, IDs kept, and append
one HISTORY entry with the old text, the new text and the why.

  amend.py --docs docs --change ID "new text" [--change ID "new text" ...]
           [--criterion ID "new acceptance criterion"] --why "reason"
           [--rejected "alternatives"] [--date YYYY-MM-DD] [--dry-run]
  amend.py --docs docs --move OLD TARGET --text "..." [--name "..."]
           [--new-criterion "..."] --why "reason" [--dry-run]

An R or N child row's "new text" is its Requirement cell; --criterion changes its
Acceptance criterion cell; a Status cell, when the table has one, is kept. An S, X, D or O line's "new
text" is what follows its bold ID (and name). HISTORY is opened for append only,
never read. Exit 0 on success, 2 on a refusal (nothing written).

A move (bucket change) takes an R/N child row or an S/X line as OLD. TARGET is a
bucket letter (R, N: a new capability, needing --name; S, X: a new line, needing
--name) or a capability ID (R2, N1: its next child). R and N children need
--new-criterion. The new ID is the next free one, counting IDs that only HISTORY
still has (the one case HISTORY is scanned, by the script, never by the agent);
OLD is retired in place with "moved to <new ID>".

Prints one line per changed ID and a final `history: <entry heading>` line, which
the skill uses to point at the entry.
"""
import argparse
import datetime
import os
import re
import sys

# Cross-skill dependency, the same way in every pack script that needs it: update-status
# owns the status words and tags, the roll-up rule and the doc read/write helpers, so
# this script imports them from that skill's script instead of copying them.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "update-status", "scripts"))
import update_status  # noqa: E402  (update-status owns the status rules)


class Refused(Exception):
    pass


ROW = r"^\| {id} \| (?P<req>[^|]*?) \| (?P<crit>[^|]*?) \|(?P<rest>(?: [^|]*? \|)?)$"
BULLET = r"^- \*\*{id}(?P<name>:\*\*|: [^*]+\*\*:) (?P<text>.*)$"


class Item:
    """One ID's line in REQUIREMENTS, and how to rewrite it."""

    def __init__(self, rid, match, kind):
        self.rid, self.m, self.kind = rid, match, kind

    @property
    def old(self):
        if self.kind == "row":
            return self.m.group("req"), self.m.group("crit")
        return self.m.group("text"), None

    def render(self, text, crit):
        if self.kind == "row":
            return f"| {self.rid} | {text} | {crit} |{self.m.group('rest')}"
        return f"- **{self.rid}{self.m.group('name')} {text}"


def find_item(req_text, rid):
    rx = re.escape(rid)
    m = re.search(ROW.format(id=rx), req_text, re.M)
    if m:
        return Item(rid, m, "row")
    m = re.search(BULLET.format(id=rx), req_text, re.M)
    if m:
        return Item(rid, m, "bullet")
    raise Refused(f"no row or line for {rid} in REQUIREMENTS "
                  "(only R/N child rows and S, X, D, O lines are amended)")


def plan_changes(req_text, changes, criteria):
    """Return [(item, old_text, old_crit, new_text, new_crit)] or raise Refused."""
    ids = [rid for rid, _ in changes]
    for rid in criteria:
        if rid not in ids:
            ids.append(rid)
    new_texts = dict(changes)
    out = []
    for rid in ids:
        item = find_item(req_text, rid)
        old_text, old_crit = item.old
        new_text = new_texts.get(rid, old_text)
        new_crit = criteria.get(rid, old_crit)
        if item.kind == "bullet" and rid in criteria:
            raise Refused(f"{rid} has no acceptance criterion to change")
        for t in (new_text, new_crit or ""):
            if "\n" in t or (item.kind == "row" and "|" in t):
                raise Refused(f"new text for {rid} can't hold a newline or, in a table row, a `|`")
        out.append((item, old_text, old_crit, new_text, new_crit))
    return out


def apply_to_requirements(req_text, planned, date):
    for item, _, _, new_text, new_crit in planned:
        line = item.render(new_text, new_crit)
        current = find_item(req_text, item.rid)
        req_text = req_text[:current.m.start()] + line + req_text[current.m.end():]
    return re.sub(r"^_Last updated: [^_]*_$", f"_Last updated: {date}_", req_text, count=1, flags=re.M)


def sentence(s):
    s = s.strip()
    return s[:-1] if s.endswith(".") else s


def describe(text, crit, changed_crit):
    return f"{text} | criterion: {crit}" if changed_crit else text


def history_entry(planned, why, rejected, date):
    ids = ", ".join(item.rid for item, *_ in planned)
    lines = [f"", f"## {date}: Amended {ids} ({ids})", ""]
    tail = f" Rejected: {sentence(rejected)}." if rejected else ""
    for item, old_text, old_crit, new_text, new_crit in planned:
        changed_crit = new_crit != old_crit
        lines.append(f"- **{item.rid}:** now: {sentence(describe(new_text, new_crit, changed_crit))}. "
                     f"{sentence(why)}.{tail}")
        lines.append(f"- **{item.rid} old text:** {describe(old_text, old_crit, changed_crit)}")
    return lines[1], "\n".join(lines) + "\n"


# ---- bucket moves ----------------------------------------------------------------

SECTIONS = {"R": "In-Scope", "N": "Non-functional", "S": "Stretch", "X": "Out-of-Scope"}
HEAD = r"^### {id}: (?P<name>.*?)(?: `(?P<tag>.)`)?[ \t]*$"


def bucket_of(rid):
    return rid[0]


def section_span(req_text, bucket):
    m = re.search(rf"^## {re.escape(SECTIONS[bucket])}[ \t]*$", req_text, re.M)
    if not m:
        raise Refused(f"REQUIREMENTS has no ## {SECTIONS[bucket]} section")
    nxt = re.search(r"^## ", req_text[m.end():], re.M)
    return m.end(), (m.end() + nxt.start()) if nxt else len(req_text)


def next_free(req_text, hist_path, prefix):
    """One above the highest number used after prefix (R, S, R2.) in REQUIREMENTS
    or HISTORY, so retired IDs are never reused. HISTORY is scanned line by line
    here, never read into the agent's context."""
    rx = re.compile(rf"(?<![A-Za-z0-9.]){re.escape(prefix)}(\d+)")
    nums = [int(n) for n in rx.findall(req_text)]
    with open(hist_path, encoding="utf-8") as f:
        for line in f:
            nums += [int(n) for n in rx.findall(line)]
    return max(nums, default=0) + 1


def roll_up_tag(tags):
    return update_status.roll_up(tags)


class Move:
    """One bucket move, planned against REQUIREMENTS before anything is written."""

    def __init__(self, req_text, hist_path, old, target, name, text, crit, date):
        if not re.fullmatch(r"([RN]\d+\.\d+|[SX]\d+)", old):
            raise Refused(f"{old} can't move: only R/N child rows and S/X lines move between buckets "
                          "(a capability heading moves child by child; D and O have no bucket)")
        if not re.fullmatch(r"[RNSX](\d+)?", target) or (target[0] in "SX" and len(target) > 1):
            raise Refused(f"target {target} must be a bucket (R, N, S, X) or a capability (R2, N1)")
        if bucket_of(old) == bucket_of(target):
            raise Refused(f"{old} is already in {SECTIONS[bucket_of(old)]}: amend it in place instead")
        self.item = find_item(req_text, old)
        old_text, old_crit = self.item.old
        if old_text.strip().startswith("_Retired"):
            raise Refused(f"{old} is retired; a retired ID never moves again")
        if not (text and text.strip()):
            raise Refused("a move needs --text: the item's text in its new bucket")
        tb = bucket_of(target)
        if tb in "RN" and not (crit and crit.strip()):
            raise Refused(f"a new {tb} child needs --new-criterion: its acceptance criterion")
        if len(target) == 1 and not (name and name.strip()):
            raise Refused(f"a new {'capability' if tb in 'RN' else 'line'} needs --name")
        for t in (name or "", text, crit or ""):
            if "\n" in t or (tb in "RN" and "|" in t):
                raise Refused("move text can't hold a newline or, in a table row, a `|`")
        self.old, self.target, self.date = old, target, date
        self.name, self.text, self.crit = (name or "").strip(), text.strip(), (crit or "").strip()
        self.old_text, self.old_crit = old_text, old_crit
        if len(target) > 1:
            if not re.search(HEAD.format(id=re.escape(target)), req_text, re.M):
                raise Refused(f"no capability {target} in REQUIREMENTS")
            prefix = f"{target}."
        else:
            prefix = tb
        self.new_id = f"{prefix}{next_free(req_text, hist_path, prefix)}"
        self.child = f"{self.new_id}.1" if len(target) == 1 and tb in "RN" else None
        self.retired = f"_Retired {date}: moved to {self.new_id}._"

    def describe_new(self):
        if self.bucket in "RN":
            body = f"{self.text} | criterion: {self.crit}"
            return f"{self.name}: {body}" if self.child else body
        return f"{self.name}: {self.text}"

    @property
    def bucket(self):
        return bucket_of(self.target)

    def dry_run_lines(self):
        changed = self.item.kind == "row"
        return [f"{self.old} old: {describe(self.old_text, self.old_crit, changed)}",
                f"{self.old} new: {self.retired}",
                f"{self.new_id} new: {self.describe_new()}"]

    def apply(self, req_text):
        cur = find_item(req_text, self.old)
        line = cur.render(self.retired, cur.old[1])
        req_text = req_text[:cur.m.start()] + line + req_text[cur.m.end():]
        if self.bucket in "SX":
            return self._add_line(req_text)
        if self.child:
            return self._add_capability(req_text)
        return self._add_child(req_text)

    def _add_line(self, req_text):
        start, end = section_span(req_text, self.bucket)
        body = req_text[start:end]
        new = f"- **{self.new_id}: {self.name}**: {self.text}"
        lines = list(re.finditer(rf"^- \*\*{self.bucket}\d+.*$", body, re.M))
        if lines:
            at = start + lines[-1].end()
            return req_text[:at] + "\n" + new + req_text[at:]
        none = re.search(r"^_None\._[ \t]*$", body, re.M)
        if none:
            return req_text[:start + none.start()] + new + req_text[start + none.end():]
        return req_text[:start] + "\n\n" + new + req_text[start:]

    def _add_capability(self, req_text):
        """A new capability goes last in its bucket (before N's _Skipped areas:_ line)."""
        start, end = section_span(req_text, self.bucket)
        skipped = re.search(r"^_Skipped areas:_", req_text[start:end], re.M)
        cut = start + skipped.start() if skipped else end
        block = (f"### {self.new_id}: {self.name} `⬜`\n\n"
                 "| ID | Requirement | Acceptance criterion | Status |\n"
                 "|----|-------------|----------------------|--------|\n"
                 f"| {self.child} | {self.text} | {self.crit} | `⬜` |\n\n")
        return req_text[:cut].rstrip("\n") + "\n\n" + block + req_text[cut:].lstrip("\n")

    def _add_child(self, req_text):
        cap = self.target
        head = re.search(HEAD.format(id=re.escape(cap)), req_text, re.M)
        rows = list(re.finditer(rf"^\| {re.escape(cap)}\.\d+ \|.*\|$", req_text, re.M))
        rows = [r for r in rows if r.start() > head.end()]
        if not rows:
            raise Refused(f"capability {cap} has no table rows to add a child under")
        last = rows[-1]
        has_status = last.group(0).count("|") == 5
        row = f"| {self.new_id} | {self.text} | {self.crit} |" + (" `⬜` |" if has_status else "")
        req_text = req_text[:last.end()] + "\n" + row + req_text[last.end():]
        if has_status and head.group("tag"):
            kids = re.findall(rf"^\| {re.escape(cap)}\.\d+ \|.*\| `(.)` \|$", req_text, re.M)
            tag = roll_up_tag(kids)
            head = re.search(HEAD.format(id=re.escape(cap)), req_text, re.M)
            line = f"### {cap}: {head.group('name')} `{tag}`"
            req_text = req_text[:head.start()] + line + req_text[head.end():]
        return req_text

    def history(self, why, rejected):
        ids = f"{self.old}, {self.new_id}"
        heading = f"## {self.date}: Moved {self.old} to {self.new_id} ({ids})"
        tail = f" Rejected: {sentence(rejected)}." if rejected else ""
        changed = self.item.kind == "row"
        lines = ["", heading, "",
                 f"- **{self.old}:** moved to {self.new_id}. {sentence(why)}.{tail}",
                 f"- **{self.old} old text:** {describe(self.old_text, self.old_crit, changed)}",
                 f"- **{self.new_id}:** new, from {self.old}: {sentence(self.describe_new())}."]
        return heading, "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--docs", default="docs")
    p.add_argument("--change", nargs=2, action="append", default=[], metavar=("ID", "TEXT"))
    p.add_argument("--criterion", nargs=2, action="append", default=[], metavar=("ID", "TEXT"))
    p.add_argument("--why")
    p.add_argument("--rejected")
    p.add_argument("--date", default=datetime.date.today().isoformat())
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--move", nargs=2, metavar=("OLD", "TARGET"))
    p.add_argument("--name")
    p.add_argument("--text")
    p.add_argument("--new-criterion")
    a = p.parse_args(argv)
    if a.move:
        return main_move(a)

    req_path = os.path.join(a.docs, "REQUIREMENTS.md")
    hist_path = os.path.join(a.docs, "HISTORY.md")
    try:
        if not a.change and not a.criterion:
            raise Refused("nothing to amend: give at least one --change or --criterion")
        with open(req_path, encoding="utf-8") as f:
            req_text = f.read()
        planned = plan_changes(req_text, a.change, dict(a.criterion))
        if a.dry_run:
            for item, old_text, old_crit, new_text, new_crit in planned:
                changed_crit = new_crit != old_crit
                print(f"{item.rid} old: {describe(old_text, old_crit, changed_crit)}")
                print(f"{item.rid} new: {describe(new_text, new_crit, changed_crit)}")
            return 0
        if not (a.why and a.why.strip()):
            raise Refused("no why given: ask the user why, then pass --why")
        if not os.path.isfile(hist_path):
            raise Refused(f"{hist_path} doesn't exist; grill-requirements creates it")
        heading, entry = history_entry(planned, a.why, a.rejected, a.date)
        new_req = apply_to_requirements(req_text, planned, a.date)
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2

    # HISTORY first, so the old text is safe before REQUIREMENTS loses it.
    # Append only: HISTORY is never read (N1.2).
    with open(hist_path, "a", encoding="utf-8") as f:
        f.write(entry)
    with open(req_path, "w", encoding="utf-8") as f:
        f.write(new_req)
    for item, *_ in planned:
        print(f"amended {item.rid}")
    print(f"history: {heading}")
    return 0


def main_move(a):
    req_path = os.path.join(a.docs, "REQUIREMENTS.md")
    hist_path = os.path.join(a.docs, "HISTORY.md")
    try:
        if a.change or a.criterion:
            raise Refused("a move runs on its own: amend the other IDs in a separate run")
        if not os.path.isfile(hist_path):
            raise Refused(f"{hist_path} doesn't exist; grill-requirements creates it")
        with open(req_path, encoding="utf-8") as f:
            req_text = f.read()
        mv = Move(req_text, hist_path, a.move[0], a.move[1], a.name, a.text, a.new_criterion, a.date)
        if a.dry_run:
            print("\n".join(mv.dry_run_lines()))
            return 0
        if not (a.why and a.why.strip()):
            raise Refused("no why given: ask the user why, then pass --why")
        heading, entry = mv.history(a.why, a.rejected)
        new_req = mv.apply(req_text)
        new_req = re.sub(r"^_Last updated: [^_]*_$", f"_Last updated: {a.date}_", new_req, count=1, flags=re.M)
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    with open(hist_path, "a", encoding="utf-8") as f:
        f.write(entry)
    with open(req_path, "w", encoding="utf-8") as f:
        f.write(new_req)
    print(f"moved {mv.old} to {mv.new_id}" + (f" ({mv.child})" if mv.child else ""))
    print(f"history: {heading}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
