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
after it, rows of a matching table appended to it. The exception is a flow file
(docs/flows/<kind>-<slug>.md, D37): a same-named one from the moved set stays its own file,
renamed with a numeric suffix. flows/INDEX.md is always written (D36): `_None._` is dropped
beside flow lines, and a set with no INDEX gets one saying `_None._`. HISTORY gets both sets' entries
interleaved by date (newest at the bottom), then the map entry. JUMPPOINT is the kept set's (the skill refreshes it after).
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
ID_RE = re.compile(rf"\b([{PREFIXES}])(\d+)((?:\.\d+)*)\b")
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
    paras = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(out))]
    extra = [p for p in re.split(r"\n\s*\n", rest) if p.strip() and p.strip() not in paras]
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


DATED = re.compile(r"^## (\d{4}-\d\d-\d\d)\b")


def merge_history(kept, moved):
    """Both sets' entries, interleaved by date so newest stays at the bottom (CONVENTIONS
    § HISTORY entries, merge-docs' exception). An undated entry keeps the date of the one
    before it; on the same date the kept set's entries come first."""
    intro, k_secs = sections(kept)
    _, m_secs = sections(moved)

    def dated(secs, source):
        out, last = [], ""
        for i, (head, body) in enumerate(secs):
            m = DATED.match(head)
            last = m.group(1) if m else last
            out.append(((last, source, i), head, body))
        return out
    entries = sorted(dated(k_secs, 0) + dated(m_secs, 1))
    tail = "".join(f"{h}\n{b.rstrip()}\n\n" for _, h, b in entries)
    return intro.rstrip("\n") + "\n\n" + tail.rstrip("\n") + "\n"


def ranges(numbers, name=str):
    """Runs of consecutive numbers, each named: ([4, 5, 7], "R{}".format) -> ["R4–R5", "R7"]."""
    out, run = [], []
    for n in sorted(numbers) + [None]:
        if run and (n is None or n != run[-1] + 1):
            out.append(f"{name(run[0])}–{name(run[-1])}" if len(run) > 1 else name(run[0]))
            run = []
        if n is not None:
            run.append(n)
    return out


def history_heading_ids(id_map, phase_map):
    """The heading's IDs: the moved set's new top-level IDs per prefix, then its new phases."""
    parts = []
    for p in PREFIXES:
        tops = {int(ID_RE.fullmatch(new).group(2)) for new in id_map.values() if new[0] == p}
        parts += ranges(tops, f"{p}{{}}".format)
    phases = ranges((int(n) for n in phase_map.values()), "{:02d}".format)
    if phases:
        parts.append("phases " + ", ".join(phases))
    return ", ".join(parts) or "no IDs"


def map_entry(date, keep, move, id_map, phase_map, branch_map):
    """The ID-map entry, in CONVENTIONS § HISTORY entries' shape: one line per renumbered
    ID, phase and branch, each starting with its new name so a grep for either finds it."""
    lines = [f"\n## {date}: merge-docs merged {move} into docs/ with {keep}, IDs renumbered "
             f"({history_heading_ids(id_map, phase_map)})\n\n",
             f"- **Kept IDs:** {keep} kept its IDs; {move}'s IDs and phase numbers moved to the next "
             f"free numbers above them, so the merged set has no clashing ID.\n"]
    lines += [f"- **{id_map[old]}:** was {old} in {move}, moved to the next free number.\n"
              for old in sorted(id_map, key=sort_key)]
    lines += [f"- **Phase {new}:** was phase {old} in {move}, moved to the next free number.\n"
              for old, new in sorted(phase_map.items())]
    lines += [f"- **Branch {new}:** was {old}, renamed with its phase.\n"
              for old, new in sorted(branch_map.items())]
    return "".join(lines)


def confirm(path, entry):
    with open(path, encoding="utf-8") as f:
        have = set(f.read().splitlines())
    missing = [l for l in entry.strip("\n").splitlines() if l and l not in have]
    if missing:
        raise MergeError(f"HISTORY entry not confirmed; missing {missing[0]!r}")


# ---------- flows (D36, D37) ----------

FLOW_REL = re.compile(r"^flows" + re.escape(os.sep) + r"(?!INDEX\.md$)[^" + re.escape(os.sep) + r"]+\.md$")
FLOWS_INDEX = "flows" + os.sep + "INDEX.md"
FLOW_LINE = re.compile(r"^[-*] .*\bF\d+\b")


def flow_renames(merged, moved_rels):
    """{old rel: new rel} for each moved flow file whose name a kept file already has:
    `<kind>-<slug>.md` becomes `<kind>-<slug>-2.md`, or the next free number."""
    taken, out = set(merged) | set(moved_rels), {}
    for rel in sorted(moved_rels):
        if FLOW_REL.match(rel) and rel in merged:
            stem, n = rel[:-3], 2
            while f"{stem}-{n}.md" in taken:
                n += 1
            out[rel] = f"{stem}-{n}.md"
            taken.add(out[rel])
    return out


def relink_flows(rel, text, renames):
    """Point a moved doc's links at the renamed flow files: `flows/old.md` everywhere, and
    the bare `old.md` inside the flows folder (INDEX and its flow files)."""
    for old, new in renames.items():
        o, n = os.path.basename(old), os.path.basename(new)
        text = re.sub(rf"(?<![\w-])flows/{re.escape(o)}", f"flows/{n}", text)
        if rel.startswith("flows" + os.sep):
            text = re.sub(rf"(?<![\w/.-]){re.escape(o)}(?![\w-])", n, text)
    return text


def tidy_index(text):
    """`_None._` says there are no flows: drop it once a flow line is listed (FLOWS-INDEX)."""
    lines = text.split("\n")
    if any(FLOW_LINE.match(l) for l in lines):
        lines = [l for l in lines if l.strip() != "_None._"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines))


def empty_index(kept, date):
    """FLOWS-INDEX's skeleton with no flows, titled like the kept set's REQUIREMENTS."""
    m = re.match(r"# (.+?)(?::[^:]*)?\n", kept.get("REQUIREMENTS.md", ""))
    name = m.group(1).strip() if m else "Project"
    return f"# {name}: Flows\n\n_Last updated: {date}_\n\n## Flows\n\n_None._\n"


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


def rename_all(root, branch_map):
    """Rename every moved branch, or none: when one rename fails, the ones before it are
    renamed back (D51, N6.3)."""
    done = []
    for old, new in branch_map.items():
        r = git(root, "branch", "-m", old, new)
        if r.returncode != 0:
            for o, n in reversed(done):
                git(root, "branch", "-m", n, o)
            raise MergeError(f"renaming {old} failed: {r.stderr.strip()}; earlier renames undone")
        done.append((old, new))


# ---------- the merge ----------

def merge(root, keep, move, date=None, rename_branches=False):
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
    renames = flow_renames(merged, moved)
    for rel, text in moved.items():
        text = relink_flows(rel, rewrite(rel, text, id_map, phase_map, branch_map), renames)
        new_rel = renames.get(rel) or rename_path(rel, phase_map)
        if new_rel not in merged:
            merged[new_rel] = text
        elif rel == "HISTORY.md":
            merged[rel] = merge_history(merged[rel], text)
        elif rel != "JUMPPOINT.md":
            merged[new_rel] = merge_md(merged[new_rel], text)

    merged[FLOWS_INDEX] = tidy_index(merged.get(FLOWS_INDEX) or empty_index(kept, date))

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
            append_text(hist, entry)
        except OSError as e:
            raise MergeError(f"HISTORY write failed: {e}")
        confirm(hist, entry)
        rename_all(root, branch_map)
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
