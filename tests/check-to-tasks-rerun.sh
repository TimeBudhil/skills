#!/usr/bin/env bash
# Checks a to-tasks re-run on a phase that already has tasks (phase 03 task 04: R6.1 re-run).
# Test seam D20: run the skill on a fixture, then check only the docs it leaves.
#
# Usage:
#   bash tests/check-to-tasks-rerun.sh <tasks-dir-before> <project-root-after> <NN-slug>
# <tasks-dir-before> is a copy of the phase's tasks/ folder taken before the run.
# Checks:
#   - every claimed or finished task (status not ready) is byte-identical after the run
#   - no task file from before was deleted
#   - new tasks are numbered from the next free number, without gaps, and are ready
#   - every R capability the phase closes, and each live child, is covered by some task
# Exits non-zero if any check fails.
set -u

pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }
fail=0

before=${1:?tasks dir before}; root=${2:?project root after}; phase=${3:?NN-slug}
pdir="$root/docs/phases/$phase"; tdir="$pdir/tasks"; req="$root/docs/REQUIREMENTS.md"

shopt -s nullglob
max=0
for f in "$before"/*.md; do
  b=$(basename "$f"); n=$((10#${b:0:2})); [ $n -gt $max ] && max=$n
  if [ ! -f "$tdir/$b" ]; then bad "$b still exists"; continue; fi
  if grep -qE '^\*\*Status:\*\* `⬜`' "$f"; then
    pass "$b was ready (may be revised)"
  else
    cmp -s "$f" "$tdir/$b" && pass "$b (claimed or done) is byte-identical" || bad "$b (claimed or done) is byte-identical"
  fi
done

new=()
for f in "$tdir"/*.md; do [ -f "$before/$(basename "$f")" ] || new+=("$f"); done
[ "${#new[@]}" -gt 0 ] && pass "re-run added ${#new[@]} task(s)" || bad "re-run added at least one task"
i=$((max+1))
for f in $(printf '%s\n' "${new[@]+"${new[@]}"}" | sort); do
  b=$(basename "$f"); want=$(printf '%02d' $i)
  [[ "$b" =~ ^${want}-[a-z0-9]+(-[a-z0-9]+)*\.md$ ]] && pass "$b takes the next free number $want" || bad "$b takes the next free number $want"
  head -1 "$f" | grep -qE "^# ${b:0:2}: .+" && pass "$b title matches its number" || bad "$b title matches its number"
  [ "$(grep -E '^\*\*Status:\*\*' "$f")" = '**Status:** `⬜` ready' ] && pass "$b is ready" || bad "$b is ready"
  ! grep -qE '^- \[[xX]\]' "$f" && pass "$b has no ticked items" || bad "$b has no ticked items"
  i=$((i+1))
done

all=("$tdir"/*.md)
covers=$(grep -hE '^\*\*Covers:\*\*' "${all[@]}")
caps=$(head -5 "$pdir/phase.md" | grep -oE 'closes [^·]*' | grep -oE 'R[0-9]+(\.[0-9]+)?')
for c in $caps; do
  echo "$covers" | grep -qE "\b$c(\.[0-9]+)?\b" && pass "phase R-id $c covered" || bad "phase R-id $c covered"
  for k in $(grep -E "^\| $c\.[0-9]+ \|" "$req" | grep -v '_Retired' | grep -oE "^\| $c\.[0-9]+" | tr -d '| '); do
    echo "$covers" | grep -qE "\b($k|$c)([^.0-9]|$)" && pass "child $k covered" || bad "child $k covered"
  done
done

exit $fail
