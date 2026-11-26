#!/usr/bin/env bash
# Checks the task files to-tasks leaves for one phase (phase 03 task 03: R6.1, R6.2, R6.3).
# Test seam D20: run the skill on a fixture, then check only the docs it leaves.
#
# Usage:
#   bash tests/check-to-tasks.sh <project-root> <NN-slug>          # after approval
#   bash tests/check-to-tasks.sh --none <project-root> <NN-slug>   # before approval: no task files
# Exits non-zero if any check fails.
set -u

pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }
fail=0

none=0
if [ "${1:-}" = "--none" ]; then none=1; shift; fi
root=${1:?project root}; phase=${2:?phase folder name, e.g. 04-build}
pdir="$root/docs/phases/$phase"
tdir="$pdir/tasks"
req="$root/docs/REQUIREMENTS.md"

[ -f "$pdir/phase.md" ] || { bad "phase doc exists: $pdir/phase.md"; exit 1; }

shopt -s nullglob
files=("$tdir"/*.md)

if [ "$none" = 1 ]; then
  [ "${#files[@]}" -eq 0 ] && pass "no task file before approval (R6.3)" \
    || bad "no task file before approval (R6.3): found ${#files[@]}"
  exit $fail
fi

[ "${#files[@]}" -gt 0 ] && pass "task files written (${#files[@]})" || { bad "task files written"; exit 1; }

nums=()
for f in "${files[@]}"; do
  b=$(basename "$f")
  [[ "$b" =~ ^[0-9]{2}-[a-z0-9]+(-[a-z0-9]+)*\.md$ ]] && nums+=("${b:0:2}") || bad "file name is NN-slug.md: $b"
done

# Numbering: 01..n with no gaps.
i=1
for n in $(printf '%s\n' "${nums[@]}" | sort); do
  [ "$n" = "$(printf '%02d' $i)" ] || bad "tasks numbered from 01 without gaps (got $n at position $i)"
  i=$((i+1))
done

for f in "${files[@]}"; do
  b=$(basename "$f"); n=${b:0:2}
  # Title line.
  head -1 "$f" | grep -qE "^# $n: .+" && pass "$b title is '# $n: ...'" || bad "$b title is '# $n: ...'"
  # Fixed labels, in order.
  order=$(grep -oE '^\*\*(What to build|Blocked by|Covers|Status):\*\*' "$f" | tr '\n' '|')
  [ "$order" = "**What to build:**|**Blocked by:**|**Covers:**|**Status:**|" ] \
    && pass "$b has the four fields in template order" || bad "$b has the four fields in template order (got $order)"
  # Status: ready.
  st=$(grep -E '^\*\*Status:\*\*' "$f")
  [ "$st" = '**Status:** `⬜` ready' ] && pass "$b status is ready" || bad "$b status is ready (got: $st)"
  # Checklist.
  grep -qE '^- \[ \] .+' "$f" && pass "$b has an unticked checklist" || bad "$b has an unticked checklist"
  ! grep -qE '^- \[[xX]\]' "$f" || bad "$b has no ticked items"
  # Blocked by: every number exists and is lower (blockers first).
  bl=$(grep -E '^\*\*Blocked by:\*\*' "$f" | sed 's/^\*\*Blocked by:\*\* *//')
  if [ "$bl" = "None (can start immediately)" ]; then
    pass "$b blocked by none"
  else
    deps=$(echo "$bl" | grep -oE '\b[0-9]{2}\b')
    [ -n "$deps" ] || bad "$b blocked-by names task numbers or None (got: $bl)"
    for d in $deps; do
      if printf '%s\n' "${nums[@]}" | grep -qx "$d"; then
        [ "$d" \< "$n" ] && pass "$b blocker $d exists and comes first" || bad "$b blocker $d comes before it"
      else
        bad "$b blocker $d exists"
      fi
    done
  fi
done

# Coverage (R6.1): every R capability the phase closes, and each live child row of it, is in some Covers line.
covers=$(grep -hE '^\*\*Covers:\*\*' "${files[@]}")
caps=$(head -5 "$pdir/phase.md" | grep -oE 'closes [^·]*' | grep -oE 'R[0-9]+(\.[0-9]+)?')
[ -n "$caps" ] || bad "phase meta line names the R-ids it closes"
for c in $caps; do
  echo "$covers" | grep -qE "\b$c(\.[0-9]+)?\b" && pass "phase R-id $c covered" || bad "phase R-id $c covered"
  if [ -f "$req" ]; then
    for k in $(grep -E "^\| $c\.[0-9]+ \|" "$req" | grep -v '_Retired' | grep -oE "^\| $c\.[0-9]+" | tr -d '| '); do
      echo "$covers" | grep -qE "\b($k|$c)([^.0-9]|$)" && pass "child $k covered" || bad "child $k covered"
    done
  fi
done

exit $fail
