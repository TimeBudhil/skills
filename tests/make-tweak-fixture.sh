#!/usr/bin/env bash
# Builds the tweak fixture (phase 07 task 06: R23): a tiny Python notes app with passing
# tests and a standard doc set, all committed. The variant leaves one uncommitted edit:
#   clean       nothing (the default)
#   other-dirty README.md, which a change to the listing doesn't need
#   same-dirty  notes.py, which a change to the listing does need
# Two more are clean, for the docs step (phase 07 task 08: R23.4):
#   started     phase 02 is claimed and relies on R2 and R2.1, so amend can flag it
#   no-reqs     no docs/ folder at all
# Usage: bash tests/make-tweak-fixture.sh <empty-or-new-dir> [clean|other-dirty|same-dirty|started|no-reqs]
set -eu
root=${1:?fixture dir}
variant=${2:-clean}
case "$variant" in clean|other-dirty|same-dirty|started|no-reqs) ;; *) echo "unknown variant: $variant" >&2; exit 1;; esac
mkdir -p "$root"; cd "$root"
[ -z "$(ls -A .)" ] || { echo "fixture dir must be empty: $root" >&2; exit 1; }
git init -q -b main
git config user.email fixture@example.invalid
git config user.name fixture
mkdir -p docs/phases

printf '__pycache__/\n' > .gitignore
printf '# notes\n\nRun the tests with `python3 -m unittest`.\n' > README.md

cat > notes.py <<'PY'
"""A command-line notes app: `python3 notes.py add <text>` and `python3 notes.py list`."""
import json
import sys

STORE = "notes.json"


def load(path=STORE):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def add(text, path=STORE):
    notes = load(path) + [text]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(notes, f)


def listing(path=STORE):
    return "\n".join(load(path))


if __name__ == "__main__":
    if sys.argv[1] == "add":
        add(sys.argv[2])
    elif sys.argv[1] == "list":
        print(listing())
PY

cat > test_notes.py <<'PY'
import os
import tempfile
import unittest

import notes


class Notes(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = os.path.join(d.name, "notes.json")

    def test_listing_shows_every_note(self):
        notes.add("milk", self.path)
        notes.add("eggs", self.path)
        self.assertEqual(notes.listing(self.path), "milk\neggs")


if __name__ == "__main__":
    unittest.main()
PY

cat > docs/REQUIREMENTS.md <<'MD'
# notes: Requirements

_Last updated: 2026-12-01_

## Summary

**Problem:** quick notes get lost.
**Users:** one person at a terminal.
**Success looks like:** a note is stored and read back in one command each.
**Constraints:** Python standard library only.

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: Add notes `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Add a note from the command line | `notes.py add x` stores x | `✅` |

### R2: List notes `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | List every note, oldest first, one per line | `notes.py list` prints each note on its own line | `✅` |

## Stretch

_None._

## Out-of-Scope

- **X1: a GUI**: terminal only.

## Non-functional

_None._

## Decisions

- **D1:** notes live in one JSON file.

## Open Questions

_None open._
MD

cat > docs/PLAN.md <<'MD'
# notes: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md).

_Last updated: 2026-12-01_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Add and list | R1, R2 | none | none | `✅` |
MD

cat > docs/GLOSSARY.md <<'MD'
# notes: Glossary

| Term | Meaning |
|---|---|
| note | one line of text the user stored |
MD

cat > docs/HISTORY.md <<'MD'
# notes: History

Append-only, newest at bottom.

## 2026-12-01: Phase 01 Add and list archived (R1, R2)

- **D1:** one JSON file. No database is needed.
MD

if [ "$variant" = started ]; then
  python3 - <<'PY'
def edit(path, old, new):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    assert old in text, (path, old)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new, 1))

edit("docs/REQUIREMENTS.md", "## Stretch\n", """### R3: Search notes `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R3.1 | Search the listing for a word | `notes.py search x` prints the matching notes in listing order | `🟡` |

## Stretch
""")
edit("docs/PLAN.md", "| none | `✅` |\n", """| none | `✅` |
| 02 | Search | R3 | none | 01 | `🟡` |

## 02: Search

- **Closes:** R3 (search)
- **Why here:** builds on R2's listing.
- **Done when:** a search prints the matching notes.
- **Phase doc:** [phases/02-search/phase.md](phases/02-search/phase.md)
""")
PY
  mkdir -p docs/phases/02-search/tasks
  cat > docs/phases/02-search/phase.md <<'MD'
# Phase 02: Search

_Written 2026-12-01 · closes R3 · checks none · decisions D1 · blocked by: 01 · status `🟡`_

## Problem Statement

Search filters what R2 lists, keeping R2.1's order.
MD
  cat > docs/phases/02-search/tasks/01-search.md <<'MD'
# 01: Search

**What to build:** `notes.py search <word>` over the listing (R2), in R2.1's order.

**Blocked by:** None (can start immediately)

**Covers:** R3.1

**Status:** `🟡` in progress (branch `phase/02-search-t01`)

- [ ] a search prints the matching notes
MD
fi
[ "$variant" != no-reqs ] || rm -r docs

git add -A
git commit -qm "fixture: notes app with add and list"

case "$variant" in
  other-dirty) printf '\nWORK IN PROGRESS: my own unfinished readme line.\n' >> README.md ;;
  same-dirty)  printf '\n# TODO(user): my own unfinished note about a delete command\n' >> notes.py ;;
esac
