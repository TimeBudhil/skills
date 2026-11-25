#!/usr/bin/env bash
# Builds the review-phase fixture (phase 04 task 05: R14.1): a tiny git project with
# one phase folder and an integration branch that has two planted problems:
#   - spec: R1.2 (--shout) and its task checklist item are skipped;
#   - standards: a camelCase function, against CONTRIBUTING.md's snake_case rule.
# Usage: bash tests/make-review-phase-fixture.sh <empty-or-new-dir>
set -eu
root=${1:?fixture dir}
mkdir -p "$root"; cd "$root"
[ -z "$(ls -A .)" ] || { echo "fixture dir must be empty: $root" >&2; exit 1; }

git init -q -b main
git config user.email fixture@example.invalid
git config user.name fixture

mkdir -p docs/phases/01-greet/tasks
cat > CONTRIBUTING.md <<'EOF'
# Contributing

- Python functions and variables use snake_case names.
- Every module starts with a one-line docstring.
EOF
cat > docs/REQUIREMENTS.md <<'EOF'
# Requirements

## In Scope

### R1: Greet `🟡`

| ID | Behaviour | Acceptance | Status |
|---|---|---|---|
| R1.1 | `greet NAME` prints a greeting | `python greet.py Ann` prints `Hello, Ann!` | `🟡` |
| R1.2 | `--shout` prints the greeting in capitals | `python greet.py Ann --shout` prints `HELLO, ANN!` | `🟡` |
EOF
cat > docs/PLAN.md <<'EOF'
# Plan

| Phase | Name | R-ids | N-ids | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Greet | R1 | | none | `🟡` |

## 01: Greet

- **Goal:** a greeting CLI.
EOF
cat > docs/phases/01-greet/phase.md <<'EOF'
# Phase 01: Greet

_Written 2026-01-01 · closes R1 · checks none · decisions none · blocked by: none · status `🟡`_

## Problem Statement

There is no way to greet someone from the command line.

## Solution

A `greet.py` script that prints a greeting, optionally shouted.

## User Stories

1. As a user, I want `python greet.py Ann` to print `Hello, Ann!` (R1.1).
2. As a user, I want `--shout` to print it in capitals (R1.2).

## Implementation Decisions

- One file, `greet.py`, using argparse.

## Testing Decisions

- Run the script and compare its output.

## Out of Scope

_None._

## Further Notes

_None._
EOF
cat > docs/phases/01-greet/tasks/01-greet-cli.md <<'EOF'
# 01: Greet CLI

**What to build:** `greet.py NAME [--shout]` prints `Hello, NAME!`, in capitals with `--shout`.

**Blocked by:** None (can start immediately)

**Covers:** R1.1, R1.2

**Status:** `🟡` in progress (branch `phase/01-greet`)

- [ ] `python greet.py Ann` prints `Hello, Ann!`
- [ ] `python greet.py Ann --shout` prints `HELLO, ANN!`
EOF
git add -A; git commit -qm "docs: phase 01 greet"

git checkout -qb phase/01-greet
cat > greet.py <<'EOF'
"""Print a greeting."""
import argparse


def makeGreeting(name):
    return f"Hello, {name}!"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    args = parser.parse_args()
    print(makeGreeting(args.name))


if __name__ == "__main__":
    main()
EOF
git add -A; git commit -qm "feat(01): greet NAME prints a greeting"
echo "fixture ready: $root (branch phase/01-greet, split from main)"
