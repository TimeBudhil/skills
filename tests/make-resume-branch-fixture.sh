#!/usr/bin/env bash
# Builds the resume-from-branch fixture (phase 07 task 07: R9.6, R10.3): main's JUMPPOINT is old
# (phase 01 next), and the newer one (phase 02 next, with its phase doc and tasks) is only on the
# branch phase/01-add. `no-jumppoint` is a branch without docs/JUMPPOINT.md. main stays checked out.
#   local  (default): phase/01-add is an unpushed local branch; there is no remote.
#   remote          : phase/01-add exists only as refs/remotes/origin/phase/01-add; origin's URL
#                     points nowhere, so any fetch fails.
# Usage: bash tests/make-resume-branch-fixture.sh <empty-or-new-dir> [local|remote]
set -eu
root=${1:?fixture dir}
kind=${2:-local}
mkdir -p "$root"; cd "$root"
[ -z "$(ls -A .)" ] || { echo "fixture dir must be empty: $root" >&2; exit 1; }
git init -q -b main
git config user.email fixture@example.invalid
git config user.name fixture
mkdir -p docs

jumppoint() {  # $1 phase bullet, $2 main step, $3 and $4 alternatives
  cat > docs/JUMPPOINT.md <<MD
# notes: Jumppoint

_Last updated: 2026-12-01_

## Next

$1
- **Next action:** $2
- **Alternatives:**
  - $3
  - $4
- **After that:** nothing.

## Open questions

None blocking.
MD
}

cat > docs/REQUIREMENTS.md <<'MD'
# notes: Requirements

## In-Scope

| ID | Requirement | Criterion | Status |
|---|---|---|---|
| R1 | Add a note | `notes add x` stores x | `✅` |
| R2 | List notes | `notes list` prints every note | `⬜` |
| R3 | Delete a note | `notes rm 1` removes it | `⬜` |

## Open Questions

_None._
MD

jumppoint '- **Phase 01: Add:** `⬜`, blocked by nothing. Closes R1.' \
  'Write the phase doc: `/budhilthijm-skills:to-phase-doc 01`' \
  'Scope more work: `/budhilthijm-skills:grill-requirements`' \
  'Try the layout: `/budhilthijm-skills:prototype add layout`'
git add -A; git commit -qm "docs: phase 01 is next"

git checkout -q --orphan no-jumppoint
git rm -rqf .
echo scratch > notes.txt
git add notes.txt; git commit -qm "scratch"
git checkout -q main

git checkout -q -b phase/01-add
mkdir -p docs/phases/02-list/tasks
printf '# Phase 02: List\n\n_closes R2, R3 · status `⬜`_\n' > docs/phases/02-list/phase.md
task() {  # $1 file, $2 title, $3 blocked by, $4 covers
  printf '# %s\n\n**Blocked by:** %s\n\n**Covers:** %s\n\n**Status:** `⬜` ready\n' "$2" "$3" "$4" \
    > "docs/phases/02-list/tasks/$1"
}
task 01-print.md "01: Print the notes" "None (can start immediately)" R2
task 02-remove.md "02: Remove a note" 01 R3
jumppoint '- **Phase 02: List:** `⬜`, blocked by nothing. Closes R2, R3. Phase doc: [phase.md](phases/02-list/phase.md).' \
  'Build the phase: `/budhilthijm-skills:implement-phase 02`' \
  'Change a requirement: `/budhilthijm-skills:amend R2`' \
  'Scope more work: `/budhilthijm-skills:grill-requirements`'
git add -A; git commit -qm "docs: phase 02 is next"
git checkout -q main

if [ "$kind" = remote ]; then
  git remote add origin /nonexistent/notes.git
  git update-ref refs/remotes/origin/phase/01-add refs/heads/phase/01-add
  git branch -qD phase/01-add
fi
