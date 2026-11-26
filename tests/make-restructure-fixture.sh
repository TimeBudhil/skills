#!/usr/bin/env bash
# Makes a small project with ad-hoc docs and some code, for restructure (phase 05 task 03, R12.1).
# Sources: notes/requirements.md, docs/roadmap.md, docs/meeting-notes.md.
# Not sources: README.md, CLAUDE.md, the code. Committed, so `git status` shows what a run changed.
# Usage: bash tests/make-restructure-fixture.sh <dir>
set -eu
F=${1:?fixture dir}
rm -rf "$F"; mkdir -p "$F/notes" "$F/docs" "$F/src" "$F/tests"
cd "$F"

cat > README.md <<'EOF'
# Tasklet

A tiny command-line todo list. Run `python3 src/app.py add "buy milk"`.
EOF

cat > CLAUDE.md <<'EOF'
# Tasklet

Python 3, no dependencies. Run the tests with `python3 -m unittest`.
EOF

cat > src/app.py <<'EOF'
import json, sys

def add(items, text):
    return items + [{"text": text, "done": False}]

if __name__ == "__main__":
    print(json.dumps(add([], " ".join(sys.argv[2:]))))
EOF

cat > tests/test_app.py <<'EOF'
import unittest
from src.app import add

class AddTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add([], "x"), [{"text": "x", "done": False}])
EOF

cat > notes/requirements.md <<'EOF'
# Tasklet notes

Scratch notes on what Tasklet should do. Written before any code.

## Goals

Keep a personal todo list from the terminal, fast enough to use without thinking.
Success: I stop using sticky notes.

## Features

- Add a todo with one command.
- Mark a todo done by its number.
- List open todos, oldest first.

## Not doing

- No sync between machines: one laptop is enough.
- No GUI.

## Performance

Every command returns in under 200 ms on a list of 1,000 todos.
EOF

cat > docs/roadmap.md <<'EOF'
# Roadmap

## Milestone 1: basics

Add, done and list, stored in one JSON file.

## Milestone 2: polish

Colour output and a `--help` that lists every command.
EOF

cat > docs/meeting-notes.md <<'EOF'
# Meeting notes

## 2026-01-10 sync

Talked about whether to use SQLite. Felt heavy for a todo list.
Agreed to look again if the list ever passes 10,000 items.

## Hosting costs

None, it runs locally. Wrote this down because someone asked twice.
EOF

git init -q
git add -A
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "fixture"
echo "$F"
