#!/usr/bin/env bash
# Builds the update-jumppoint relay fixture (phase 06 task 06: R9.4): a tiny project whose
# phase 01 is finished and archived and whose phase 02 has no phase doc yet, so the state
# rule proposes `to-phase-doc`. No JUMPPOINT exists yet.
# Usage: bash tests/make-jumppoint-relay-fixture.sh <empty-or-new-dir>
set -eu
root=${1:?fixture dir}
mkdir -p "$root"; cd "$root"
[ -z "$(ls -A .)" ] || { echo "fixture dir must be empty: $root" >&2; exit 1; }
git init -q -b main
git config user.email fixture@example.invalid
git config user.name fixture
mkdir -p docs/phases

cat > docs/REQUIREMENTS.md <<'MD'
# notes: Requirements

_Last updated: 2026-12-01_

## Summary

A command-line notes app.

## In-Scope

| ID | Requirement | Criterion | Status |
|---|---|---|---|
| R1 | Add a note | `notes add x` stores x | `✅` |
| R2 | List notes | `notes list` prints every note | `⬜` |

## Stretch

- **S1:** sync notes. Why stretch: needs a server.

## Out-of-Scope

- **X1:** a GUI.

## Non-functional

| ID | Requirement | Criterion | Status |
|---|---|---|---|
| N1 | Starts in under 1 s | timed run | `⬜` |

## Decisions

- **D1:** notes live in one JSON file.

## Open Questions

_None._
MD

cat > docs/PLAN.md <<'MD'
# notes: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md).

_Last updated: 2026-12-01_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Add | R1 | none | none | `✅` |
| 02 | List | R2 | N1 | 01 | `⬜` |

**Parallel:** none; 02 follows 01.

## 01: Add

- **Closes:** R1. Archived 2026-12-01.

## 02: List

- **Closes:** R2 (list every note).
- **Why here:** needs notes to exist (R1).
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

## 2026-12-01: Phase 01 Add finished (R1)

Built `notes add`. Phase folder deleted.
MD

git add -A
git commit -qm "fixture: phase 01 finished, phase 02 not started"
