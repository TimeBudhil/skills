#!/usr/bin/env python3
"""amend: change requirement or decision text in place, IDs kept, and append
one HISTORY entry with the old text, the new text and the why.

  amend.py --docs docs --change ID "new text" [--change ID "new text" ...]
           [--criterion ID "new acceptance criterion"] --why "reason"
           [--rejected "alternatives"] [--date YYYY-MM-DD] [--dry-run]

An R or N child row's "new text" is its Requirement cell; --criterion changes its
Acceptance criterion cell; a Status cell, when the table has one, is kept. An S, X, D or O line's "new
text" is what follows its bold ID (and name). HISTORY is opened for append only,
never read. Exit 0 on success, 2 on a refusal (nothing written).

Prints one line per changed ID and a final `history: <entry heading>` line, which
the skill uses to point at the entry.
"""
import argparse
import datetime
import os
import re
import sys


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


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--docs", default="docs")
    p.add_argument("--change", nargs=2, action="append", default=[], metavar=("ID", "TEXT"))
    p.add_argument("--criterion", nargs=2, action="append", default=[], metavar=("ID", "TEXT"))
    p.add_argument("--why")
    p.add_argument("--rejected")
    p.add_argument("--date", default=datetime.date.today().isoformat())
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args(argv)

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


if __name__ == "__main__":
    sys.exit(main())
