#!/usr/bin/env bash
# Builds the implement-phase fixture (phase 04 task 02: R7.1, R7.2, R7.4): a tiny git
# project, a calculator CLI, with one phase of three tasks:
#   01 add, 02 mul (independent), 03 both (blocked by 01 and 02).
# The default branch `main` is tagged `fixture-base`, so a check can tell whether
# anything was committed to it.
# With `--stale NN` (phase 04 task 03), task NN is planted as claimed by branch
# `phase/01-calc-tNN`, a branch that doesn't exist: a stale claim.
# With `--finished` (phase 06 task 07: R7.6, R7.7), the phase is finished: the integration
# branch `phase/01-calc` exists, every task on it is `✅` with its checklist ticked, and
# main is still at `fixture-base`.
# Usage: bash tests/make-implement-phase-fixture.sh <empty-or-new-dir> [--stale NN | --finished]
set -eu
root=${1:?fixture dir}
stale=""; [ "${2:-}" = "--stale" ] && stale=${3:?task number}
finished=""; [ "${2:-}" = "--finished" ] && finished=1
repo=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$root"; cd "$root"
[ -z "$(ls -A .)" ] || { echo "fixture dir must be empty: $root" >&2; exit 1; }

git init -q -b main
git config user.email fixture@example.invalid
git config user.name fixture

mkdir -p docs/phases/01-calc/tasks tests
cat > calc.py <<'EOF'
"""calc: a tiny calculator CLI."""
import argparse


def main(argv=None):
    parser = argparse.ArgumentParser(prog="calc")
    parser.add_subparsers(dest="command")
    parser.parse_args(argv)
    parser.print_usage()


if __name__ == "__main__":
    main()
EOF
touch tests/__init__.py
cat > CONTRIBUTING.md <<'EOF'
# Contributing

- Python, standard library only. Tests use unittest: `python3 -m unittest`.
EOF
cat > docs/REQUIREMENTS.md <<'EOF'
# Requirements

## In Scope

### R1: Calculate `⬜`

| ID | Behaviour | Acceptance | Status |
|---|---|---|---|
| R1.1 | `add A B` prints the sum | `python3 calc.py add 2 3` prints `5` | `⬜` |
| R1.2 | `mul A B` prints the product | `python3 calc.py mul 2 3` prints `6` | `⬜` |
| R1.3 | `both A B` prints the sum then the product | `python3 calc.py both 2 3` prints `5 6` | `⬜` |
EOF
cat > docs/PLAN.md <<'EOF'
# Plan

| Phase | Name | R-ids | N-ids | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Calc | R1 | | none | `⬜` |

## 01: Calc

- **Goal:** a calculator CLI with add, mul and both.
EOF
printf '# History\n' > docs/HISTORY.md
cat > docs/phases/01-calc/phase.md <<'EOF'
# Phase 01: Calc

_Written 2026-01-01 · closes R1 · checks none · decisions none · blocked by: none · status `⬜`_

## Problem Statement

There is no way to add or multiply two integers from the command line.

## Solution

`calc.py` gets three subcommands: `add`, `mul`, and `both`, which prints both results.

## User Stories

1. As a user, I want `python3 calc.py add 2 3` to print `5` (R1.1).
2. As a user, I want `python3 calc.py mul 2 3` to print `6` (R1.2).
3. As a user, I want `python3 calc.py both 2 3` to print `5 6` (R1.3).

## Implementation Decisions

- One file, `calc.py`, using argparse subcommands. Integers only.

## Testing Decisions

- **Seam:** the CLI. Tests in `tests/test_calc.py` run `python3 calc.py ...` with subprocess and compare stdout. Run them with `python3 -m unittest`.
- **Fixtures:** none.
- **Checks:** each subcommand's output for `2 3`.

## Out of Scope

_None._

## Further Notes

_None._
EOF
task() { # num slug title what blocked covers
  cat > "docs/phases/01-calc/tasks/$1-$2.md" <<EOF
# $1: $3

**What to build:** $4

**Blocked by:** $5

**Covers:** $6

**Status:** \`⬜\` ready

- [ ] $7
EOF
}
task 01 add Add '`python3 calc.py add A B` prints A + B.' 'None (can start immediately)' R1.1 \
  '`python3 calc.py add 2 3` prints `5`'
task 02 mul Mul '`python3 calc.py mul A B` prints A * B.' 'None (can start immediately)' R1.2 \
  '`python3 calc.py mul 2 3` prints `6`'
task 03 both Both '`python3 calc.py both A B` prints the sum and the product, space-separated, reusing add and mul.' '01, 02' R1.3 \
  '`python3 calc.py both 2 3` prints `5 6`'

if [ -n "$stale" ]; then
  python3 "$repo/skills/update-status/scripts/update_status.py" --docs docs --phase 01 \
    --task "$stale" --status in-progress --branch "phase/01-calc-t$stale" >/dev/null
fi
git add -A
git commit -qm "fixture: calc project with phase 01"
git tag fixture-base

if [ -n "$finished" ]; then
  git checkout -q -b phase/01-calc
  for t in 01 02 03; do
    echo "task $t" > "t$t.txt"
    python3 "$repo/skills/update-status/scripts/update_status.py" --docs docs --phase 01 \
      --task "$t" --status verified --branch phase/01-calc >/dev/null
  done
  for f in docs/phases/01-calc/tasks/*.md; do
    sed 's/^- \[ \]/- [x]/' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  done
  git add -A
  git commit -qm "fixture: every task of phase 01 verified"
  git checkout -q main
fi
