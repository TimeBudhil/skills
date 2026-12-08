#!/usr/bin/env python3
"""merge-docs: merge two doc sets into one at the repo root docs/ (R19.3, R19.4, N6.3).

One set keeps its IDs (--keep). The other's (--move) R, N, S, X, D, O and F ids and
phase numbers move to the next free numbers above the kept set's highest (D25, D50),
and every reference in its docs, phases and tasks is rewritten. With --rename-branches,
the moved set's phase branches are renamed by the same map, mentions included (D51).

Order (N6.3): build the merged set in a staging folder, append one HISTORY entry with
the full old-to-new map, confirm it by grep, and only then rename branches, put the
set at <root>/docs and delete the sources. Any failure before that leaves the sources.

Same-named files are merged by `## ` section: the kept text first, the moved text
after it, rows of a matching table appended to it. HISTORY gets the moved entries,
then the map entry. JUMPPOINT is the kept set's (the skill refreshes it after).
GLOSSARY rows are merged as they are; clashing terms are the skill's to ask (R19.5).

Usage: merge_docs.py --keep backend/docs --move frontend/docs [--root .]
                     [--rename-branches] [--date YYYY-MM-DD]
Stdlib only.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile

PREFIXES = "RNSXDOF"
ID_RE = re.compile(r"\b([RNSXDOF])(\d+)((?:\.\d+)*)\b")
# Contexts a two-digit phase number appears in.
PHASE_PATH_RE = re.compile(r"(?<=\bphases/)(\d\d)(?=-)")
PHASE_LIST_RE = re.compile(
    r"(\b(?:[Pp]hases?|blocked by:)[ \t]+)(\d\d(?:(?:,[ \t]*|[ \t]+(?:and|or)[ \t]+)\d\d)*)\b")
PHASE_HEAD_RE = re.compile(r"^(## )(\d\d)(?=:)", re.M)
TWO_DIGITS = re.compile(r"\b\d\d\b")


class MergeError(Exception):
    pass


def append_text(path, text):
    """Append to a file: the HISTORY write."""
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)


# ---------- reading a doc set ----------

def load_set(path):
    """{relative path: text} for every file in a doc set."""
    files = {}
    for base, _, names in os.walk(path):
        for n in names:
            p = os.path.join(base, n)
            with open(p, encoding="utf-8") as f:
                files[os.path.relpath(p, path)] = f.read()
    return files


def ids_in(files):
    """{prefix: {top-level number}} and the set of full ID tokens used."""
    tops, tokens = {p: set() for p in PREFIXES}, set()
    for text in files.values():
        for m in ID_RE.finditer(text):
            tops[m.group(1)].add(int(m.group(2)))
            tokens.add(m.group(0))
    return tops, tokens


def plan_table_columns(lines, i):
    """Column indexes of `#` and `Blocked by` when line i is a PLAN Phases table header."""
    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    if "#" in cells and "Blocked by" in cells:
        return cells.index("#"), cells.index("Blocked by")
    return None


def map_plan_tables(text, fn):
    """Apply fn to every two-digit number in the `#` and `Blocked by` cells of PLAN tables."""
    lines, cols = text.split("\n"), None
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            cols = None
            continue
        if cols is None:
            cols = plan_table_columns(lines, i) or ()
            continue
        if not cols or re.match(r"^\|[\s|:-]+$", line):
            continue
        cells = line.split("|")
        for c in cols:
            if c + 1 < len(cells):
                cells[c + 1] = TWO_DIGITS.sub(lambda m: fn(m.group(0)), cells[c + 1])
        lines[i] = "|".join(cells)
    return "\n".join(lines)


def map_phases(rel, text, fn):
    """Apply fn (old two-digit -> new) to every phase-number context in one file."""
    text = PHASE_PATH_RE.sub(lambda m: fn(m.group(1)), text)
    text = PHASE_LIST_RE.sub(
        lambda m: m.group(1) + TWO_DIGITS.sub(lambda n: fn(n.group(0)), m.group(2)), text)
    if os.path.basename(rel) == "PLAN.md":
        text = PHASE_HEAD_RE.sub(lambda m: m.group(1) + fn(m.group(2)), text)
        text = map_plan_tables(text, fn)
    return text


def phases_in(files):
    found = set()

    def note(n):
        found.add(n)
        return n
    for rel, text in files.items():
        map_phases(rel, text, note)
        parts = rel.split(os.sep)
        if len(parts) > 1 and parts[0] == "phases" and re.match(r"\d\d-", parts[1]):
            found.add(parts[1][:2])
    return found


# ---------- the map ----------

def build_map(kept, moved):
    kept_tops, _ = ids_in(kept)
    moved_tops, moved_tokens = ids_in(moved)
    top_map = {}
    for p in PREFIXES:
        nxt = max(kept_tops[p], default=0) + 1
        for n in sorted(moved_tops[p]):
            top_map[(p, n)] = nxt
            nxt += 1
    id_map = {}
    for tok in moved_tokens:
        m = ID_RE.fullmatch(tok)
        id_map[tok] = f"{m.group(1)}{top_map[(m.group(1), int(m.group(2)))]}{m.group(3)}"
    kept_phases = [int(n) for n in phases_in(kept)]
    nxt = max(kept_phases, default=0) + 1
    phase_map = {}
    for n in sorted(phases_in(moved)):
        phase_map[n] = f"{nxt:02d}"
        nxt += 1
    return id_map, phase_map


def sort_key(tok):
    m = ID_RE.fullmatch(tok)
    return PREFIXES.index(m.group(1)), int(m.group(2)), [int(x) for x in m.group(3).split(".")[1:]]


def rewrite(rel, text, id_map, phase_map, branch_map):
    text = ID_RE.sub(lambda m: id_map.get(m.group(0), m.group(0)), text)
    text = map_phases(rel, text, lambda n: phase_map.get(n, n))
    for old in sorted(branch_map, key=len, reverse=True):
        text = re.sub(rf"{re.escape(old)}(?![\w-])", branch_map[old], text)
    return text


def rename_path(rel, phase_map):
    parts = rel.split(os.sep)
    if len(parts) > 1 and parts[0] == "phases" and parts[1][:2] in phase_map:
        parts[1] = phase_map[parts[1][:2]] + parts[1][2:]
    return os.sep.join(parts)


# ---------- merging markdown ----------

def sections(text):
    """(intro, [(heading line, body)]) split on `## ` headings."""
    chunks = re.split(r"^(?=## )", text, flags=re.M)
    intro, out = chunks[0], []
    for c in chunks[1:]:
        head, _, body = c.partition("\n")
        out.append((head.strip(), body))
    return intro, out


def tables(lines):
    """[(start, end)] of runs of `|` lines."""
    runs, start = [], None
    for i, l in enumerate(lines + [""]):
        if l.startswith("|") and start is None:
            start = i
        elif not l.startswith("|") and start is not None:
            runs.append((start, i))
            start = None
    return runs


def is_list(para):
    return all(l.startswith("- ") for l in para.strip("\n").split("\n"))


def merge_body(kept, moved):
    k_lines, m_lines = kept.rstrip("\n").split("\n"), moved.strip("\n").split("\n")
    k_tables = {k_lines[s].strip(): (s, e) for s, e in tables(k_lines)}
    inserts, drop = {}, set()
    # Tables under ### headings (REQUIREMENTS' R and N rows) stay with their heading.
    has_subheads = any(l.startswith("### ") for l in m_lines)
    for s, e in ([] if has_subheads else tables(m_lines)):
        hit = k_tables.get(m_lines[s].strip())
        if hit:
            rows = [r for r in m_lines[s + 2:e] if r not in k_lines[hit[0]:hit[1]]]
            inserts.setdefault(hit[1], []).extend(rows)
            drop.update(range(s, e))
    out = []
    for i, l in enumerate(k_lines + [""]):
        out += inserts.get(i, [])
        if i < len(k_lines):
            out.append(l)
    rest = "\n".join(l for i, l in enumerate(m_lines) if i not in drop).strip("\n")
    paras = re.split(r"\n\s*\n", "\n".join(out))
    extra = [p for p in re.split(r"\n\s*\n", rest) if p.strip() and p not in paras]
    body = "\n".join(out).rstrip("\n")
    for p in extra:
        # A moved list continues a kept list without a blank line between them.
        joiner = "\n" if is_list(body.rsplit("\n\n", 1)[-1]) and is_list(p) else "\n\n"
        body += joiner + p
    return body + "\n\n"


def merge_md(kept, moved):
    intro, k_secs = sections(kept)
    m_intro, m_secs = sections(moved)
    # The moved intro loses its title and date lines; the rest merges like a section.
    m_intro = "\n".join(l for l in m_intro.split("\n")
                        if not l.startswith("# ") and not l.startswith("_Last updated"))
    if m_intro.strip():
        intro = merge_body(intro, m_intro)
    k_heads = [h for h, _ in k_secs]
    merged = dict(k_secs)
    pending, before = [], {}
    for h, body in m_secs:
        if h in merged:
            merged[h] = merge_body(merged[h], body)
            before.setdefault(h, []).extend(pending)
            pending = []
        else:
            pending.append((h, body))
    out = [intro.rstrip("\n") + "\n\n"]
    for h in k_heads:
        for nh, nb in before.get(h, []):
            out.append(f"{nh}\n{nb.rstrip()}\n\n")
        out.append(f"{h}\n{merged[h].rstrip()}\n\n")
    for nh, nb in pending:
        out.append(f"{nh}\n{nb.rstrip()}\n\n")
    return "".join(out).rstrip("\n") + "\n"


def merge_history(kept, moved):
    _, m_secs = sections(moved)
    tail = "".join(f"{h}\n{b.rstrip()}\n\n" for h, b in m_secs)
    return kept.rstrip("\n") + "\n\n" + tail.rstrip("\n") + "\n"


def map_entry(date, keep, move, id_map, phase_map, branch_map):
    lines = [f"\n## {date}: merge-docs merged {move} into docs/ with {keep}, IDs renumbered (ID map)\n\n",
             f"- **Kept IDs:** {keep}. **Moved:** {move}, to the next free numbers (D25, D50).\n"]
    lines += [f"- **{old} → {id_map[old]}**\n" for old in sorted(id_map, key=sort_key)]
    lines += [f"- **phase {old} → phase {new}**\n" for old, new in sorted(phase_map.items())]
    lines += [f"- **branch {old} → {new}**\n" for old, new in sorted(branch_map.items())]
    return "".join(lines)


def confirm(path, entry):
    with open(path, encoding="utf-8") as f:
        have = set(f.read().splitlines())
    missing = [l for l in entry.strip("\n").splitlines() if l and l not in have]
    if missing:
        raise MergeError(f"HISTORY entry not confirmed; missing {missing[0]!r}")


# ---------- git ----------

def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)


def phase_folders(files):
    return {rel.split(os.sep)[1] for rel in files
            if rel.startswith("phases" + os.sep) and rel.count(os.sep) >= 2}


def branch_renames(root, kept, moved, phase_map):
    """Moved phase branches: `phase/NN-slug` or `phase/NN-slug-...` for a moved phase folder."""
    r = git(root, "branch", "--format=%(refname:short)")
    if r.returncode != 0:
        raise MergeError(f"--rename-branches needs a git repo at {root}: {r.stderr.strip()}")
    folders = phase_folders(moved)
    both = folders & phase_folders(kept)
    if both:
        raise MergeError(f"both sets have phase folder(s) {sorted(both)}; "
                         "their branches can't be told apart, rename them by hand")
    out = {}
    for name in r.stdout.split():
        for folder in folders:
            if name == f"phase/{folder}" or name.startswith(f"phase/{folder}-"):
                out[name] = f"phase/{phase_map[folder[:2]]}{name[len('phase/') + 2:]}"
    return out


# ---------- the merge ----------

def merge(root, keep, move, date=None, rename_branches=False, append=append_text):
    """Merge <root>/<move> into <root>/<keep>'s IDs at <root>/docs. Returns the maps."""
    root = os.path.abspath(root)
    date = date or datetime.date.today().isoformat()
    keep_dir, move_dir = os.path.join(root, keep), os.path.join(root, move)
    out_dir = os.path.join(root, "docs")
    for d in (keep_dir, move_dir):
        if not os.path.isfile(os.path.join(d, "REQUIREMENTS.md")):
            raise MergeError(f"{d} is not a doc set in the pack's layout (no REQUIREMENTS.md)")
    sources = {os.path.realpath(keep_dir), os.path.realpath(move_dir)}
    if os.path.exists(out_dir) and os.path.realpath(out_dir) not in sources:
        raise MergeError(f"{out_dir} exists and is neither source; move it first")

    kept, moved = load_set(keep_dir), load_set(move_dir)
    id_map, phase_map = build_map(kept, moved)
    branch_map = branch_renames(root, kept, moved, phase_map) if rename_branches else {}

    merged = dict(kept)
    for rel, text in moved.items():
        new_rel, text = rename_path(rel, phase_map), rewrite(rel, text, id_map, phase_map, branch_map)
        if new_rel not in merged:
            merged[new_rel] = text
        elif rel == "HISTORY.md":
            merged[rel] = merge_history(merged[rel], text)
        elif rel != "JUMPPOINT.md":
            merged[new_rel] = merge_md(merged[new_rel], text)

    entry = map_entry(date, keep, move, id_map, phase_map, branch_map)
    stage = tempfile.mkdtemp(prefix=".merge-docs-", dir=root)
    try:
        for rel, text in merged.items():
            p = os.path.join(stage, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        hist = os.path.join(stage, "HISTORY.md")
        try:
            append(hist, entry)
        except OSError as e:
            raise MergeError(f"HISTORY write failed: {e}")
        confirm(hist, entry)
        for old, new in branch_map.items():
            r = git(root, "branch", "-m", old, new)
            if r.returncode != 0:
                raise MergeError(f"renaming {old} failed: {r.stderr.strip()}")
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise

    # Confirmed: now, and only now, the sources go.
    for d in (keep_dir, move_dir):
        shutil.rmtree(d)
    os.rename(stage, out_dir)
    return id_map, phase_map, branch_map


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".", help="repo root; the merged set goes to <root>/docs")
    ap.add_argument("--keep", required=True, help="doc set that keeps its IDs, relative to --root")
    ap.add_argument("--move", required=True, help="doc set whose IDs move, relative to --root")
    ap.add_argument("--rename-branches", action="store_true", help="rename the moved phase branches")
    ap.add_argument("--date", help="HISTORY entry date (default today)")
    a = ap.parse_args(argv)
    try:
        id_map, phase_map, branch_map = merge(a.root, a.keep, a.move, a.date, a.rename_branches)
    except MergeError as e:
        print(f"merge-docs: {e}; sources left in place", file=sys.stderr)
        return 1
    print(f"merged into {os.path.join(a.root, 'docs')}: {len(id_map)} IDs, "
          f"{len(phase_map)} phases, {len(branch_map)} branches renamed")
    for old in sorted(id_map, key=sort_key):
        print(f"{old} -> {id_map[old]}")
    for old, new in sorted(phase_map.items()):
        print(f"phase {old} -> phase {new}")
    for old, new in sorted(branch_map.items()):
        print(f"branch {old} -> {new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
