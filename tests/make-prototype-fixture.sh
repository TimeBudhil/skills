#!/usr/bin/env bash
# Builds a throwaway project for a prototype run (phase 06 task 13): git-initialised,
# with docs/REQUIREMENTS.md (two decisions), docs/HISTORY.md, docs/GLOSSARY.md, no .gitignore.
# Usage: bash tests/make-prototype-fixture.sh <dir>
set -eu
F=$1
mkdir -p "$F/docs"
cd "$F"
git init -q
git config user.name fixture
git config user.email fixture@example.invalid

cat > docs/REQUIREMENTS.md <<'EOF'
# Tasklist: Requirements

_Last updated: 2026-12-01_

## In-Scope

### R1: Tasks `⬜`

| ID | Requirement | Acceptance criterion | Status |
|---|---|---|---|
| R1.1 | A task moves between open, done and archived | Each move is shown in the list | `⬜` |

## Stretch

_None._

## Out-of-Scope

_None._

## Non-functional

_None._

## Decisions

- **D1:** Tasks live in memory; no backend yet.
- **D2:** One list per user.

## Open Questions

_None._
EOF

cat > docs/HISTORY.md <<'EOF'
# Tasklist: History

## 2026-12-01: Requirements gathered (R1, D1, D2)

- **D1:** Tasks live in memory. Keeps the first version small. Rejected: a SQLite file.
- **D2:** One list per user. Nobody asked for more. Rejected: many lists.
EOF

cat > docs/GLOSSARY.md <<'EOF'
# Tasklist: Glossary

_Last updated: 2026-12-01_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Task | One item on the list, open, done or archived | todo |
EOF

git add -A
git commit -qm "fixture: tasklist docs"
