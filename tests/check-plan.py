#!/usr/bin/env python3
"""Check a docs/PLAN.md written by to-plan (D20 seam: check only the docs it leaves).

Usage:
  check-plan.py <project-root>
      shape (template headings and labels), coverage (R4.1), Blocked by (R4.2),
      done phases one line (D17), no task text (D5), budget (N1.5)
  ... --frozen <before.md> NN [NN ...]
      also: each listed phase's table row and section are byte-identical to <before.md> (R4.3)
  ... --has R12
      also: R12 (whole or by children) is in some phase
"""
import pathlib
import re
import sys

FAILS = []


def fail(msg):
    print("FAIL:", msg)
    FAILS.append(msg)


args = sys.argv[1:]
docs = pathlib.Path(args[0]) / "docs"
plan_p, req_p = docs / "PLAN.md", docs / "REQUIREMENTS.md"
if not plan_p.exists():
    print("FAIL: no docs/PLAN.md")
    sys.exit(1)
plan = plan_p.read_text()
lines = plan.splitlines()
req = req_p.read_text()

# budget (N1.5)
if len(lines) > 150:
    fail(f"PLAN is {len(lines)} lines (> 150)")

# headings, in template order
h2 = [l for l in lines if l.startswith("## ")]
if not h2 or h2[0] != "## Phases":
    fail(f"first ## heading must be '## Phases', got {h2[:1]}")
if not h2 or h2[-1] != "## Not planned":
    fail("last ## heading must be '## Not planned'")
sections = h2[1:-1]
for h in sections:
    if not re.fullmatch(r"## \d\d: .+", h):
        fail(f"unexpected heading {h!r}")
if not re.search(r"^_Last updated: \d{4}-\d\d-\d\d_$", plan, re.M):
    fail("no _Last updated_ line")
if not re.search(r"^\*\*Parallel:\*\* ", plan, re.M):
    fail("no **Parallel:** line")

# phases table
rows = []
in_tab = False
for l in lines:
    if l.startswith("| # | Phase |"):
        in_tab = True
        continue
    if in_tab:
        if not l.startswith("|"):
            break
        if l.startswith("|---"):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) != 6:
            fail(f"table row has {len(cells)} cells: {l}")
            continue
        rows.append(cells)
if not rows:
    fail("no Phases table rows")
nums = [c[0] for c in rows]
if len(set(nums)) != len(nums):
    fail("duplicate phase numbers")
for c in rows:
    if not re.fullmatch(r"\d\d", c[0]):
        fail(f"phase number {c[0]!r}")
    if not (c[4] == "none" or re.fullmatch(r"\d\d(, \d\d)*", c[4])):
        fail(f"phase {c[0]} Blocked by {c[4]!r} (R4.2)")
    else:
        for b in re.findall(r"\d\d", c[4]):
            if b not in nums:
                fail(f"phase {c[0]} blocked by unknown phase {b}")
    if not re.fullmatch(r"`(⬜|🟡|🔵|✅)`", c[5]):
        fail(f"phase {c[0]} status {c[5]!r}")

# one ## NN: section per phase that isn't done; done phases are one line (D17)
sec_nums = [h[3:5] for h in sections]
for c in rows:
    done = c[5] == "`✅`"
    if done and c[0] in sec_nums:
        fail(f"done phase {c[0]} still has a section (D17)")
    if not done and c[0] not in sec_nums:
        fail(f"phase {c[0]} has no ## section")
for n in sec_nums:
    if n not in nums:
        fail(f"section {n} has no table row")
LABELS = ["Closes", "Why here", "Done when", "Phase doc"]
for i, l in enumerate(lines):
    if re.fullmatch(r"## \d\d: .+", l):
        got = []
        for m in lines[i + 1:]:
            if m.startswith("## "):
                break
            mm = re.match(r"- \*\*(.+?):\*\*", m)
            if mm:
                got.append(mm.group(1))
        if got != LABELS:
            fail(f"{l}: labels {got} != {LABELS}")

# no task text (D5)
for l in lines:
    if re.match(r"\s*- \[[ x]\]", l) or "**What to build:**" in l or "**Covers:**" in l:
        fail(f"task text in PLAN: {l.strip()}")

# coverage (R4.1): every In-Scope capability with work to do in exactly one phase, whole or by children
inscope = req.split("\n## In-Scope", 1)[1].split("\n## ", 1)[0]
caps = [m.group(1) for m in re.finditer(r"^### (R\d+):(.*)$", inscope, re.M)
        if "_Retired" not in m.group(2)]
children = {}
for m in re.finditer(r"^\| (R\d+)\.(\d+) \|(.*)$", inscope, re.M):
    if "_Retired" not in m.group(3):
        children.setdefault(m.group(1), []).append(f"{m.group(1)}.{m.group(2)}")
where = {}
for c in rows:
    for rid in re.findall(r"R\d+(?:\.\d+)?", c[2]):
        where.setdefault(rid, []).append(c[0])
for cap in caps:
    whole = where.get(cap, [])
    kids = {k: where.get(k, []) for k in children.get(cap, [])}
    if whole and any(kids.values()):
        fail(f"{cap} listed whole and by children")
    elif len(whole) > 1:
        fail(f"{cap} in phases {whole} (must be exactly one)")
    elif not whole:
        # D64: a built row counts under the phase that lists its capability's other children
        built = set(re.findall(r"^\| (R\d+\.\d+) \|.*\| `(?:🔵|✅)` \|$", inscope, re.M))
        if kids and not any(kids.values()) and set(kids) <= built:
            continue  # fully built: PLAN orders work still to do
        if not any(kids.values()) or any(not v and k not in built for k, v in kids.items()):
            fail(f"{cap} not in any phase (or some of its children missing)")
        for k, v in kids.items():
            if len(v) > 1:
                fail(f"{k} in phases {v}")
for rid in where:
    if rid.split(".")[0] not in caps:
        fail(f"{rid} in PLAN is not an In-Scope R-id")


def row_of(ls, n):
    return next((l for l in ls if l.startswith(f"| {n} |")), None)


def sec_of(ls, n):
    out, on = [], False
    for l in ls:
        if l.startswith("## "):
            on = l.startswith(f"## {n}: ")
        if on:
            out.append(l)
    while out and out[-1] == "":
        out.pop()
    return out


i = 1
while i < len(args):
    if args[i] == "--frozen":
        before = pathlib.Path(args[i + 1]).read_text().splitlines()
        i += 2
        while i < len(args) and re.fullmatch(r"\d\d", args[i]):
            n = args[i]
            i += 1
            if row_of(before, n) != row_of(lines, n):
                fail(f"frozen phase {n} row changed:\n  {row_of(before, n)}\n  {row_of(lines, n)}")
            if sec_of(before, n) != sec_of(lines, n):
                fail(f"frozen phase {n} section changed")
    elif args[i] == "--has":
        rid = args[i + 1]
        i += 2
        if not any(k == rid or k.startswith(rid + ".") for k in where):
            fail(f"{rid} not in any phase")
    else:
        print("unknown arg", args[i])
        sys.exit(2)

print(f"{len(lines)} lines, {len(rows)} phases, {len(caps)} capabilities")
if FAILS:
    print(f"{len(FAILS)} failure(s)")
    sys.exit(1)
print("PASS")
