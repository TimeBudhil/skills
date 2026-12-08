#!/usr/bin/env bash
# Builds a throwaway project for a wireframe run (phase 06 task 15): git-initialised,
# with docs/REQUIREMENTS.md, docs/HISTORY.md and docs/GLOSSARY.md, no .gitignore.
# Usage: bash tests/make-wireframe-fixture.sh <dir>
set -eu
F=$1
mkdir -p "$F/docs"
cd "$F"
git init -q
git config user.name fixture
git config user.email fixture@example.invalid

cat > docs/REQUIREMENTS.md <<'MD'
# Tasklist: Requirements

_Last updated: 2026-12-01_

## In-Scope

### R1: Tasks `⬜`

| ID | Requirement | Acceptance criterion | Status |
|---|---|---|---|
| R1.1 | A user adds a task from the task list | The new task shows in the list | `⬜` |
| R1.2 | A user edits a task's title from its detail screen | The list shows the new title | `⬜` |

## Stretch

_None._

## Out-of-Scope

_None._

## Non-functional

_None._

## Decisions

- **D1:** Tasks live in memory; no backend yet.

## Open Questions

_None._
MD

cat > docs/HISTORY.md <<'MD'
# Tasklist: History

## 2026-12-01: Requirements gathered (R1, D1)

- **D1:** Tasks live in memory. Keeps the first version small. Rejected: a SQLite file.
MD

cat > docs/GLOSSARY.md <<'MD'
# Tasklist: Glossary

_Last updated: 2026-12-01_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Task | One item on the list | todo |
MD

git add -A
git commit -qm "fixture: tasklist docs"
