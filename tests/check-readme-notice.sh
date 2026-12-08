#!/usr/bin/env bash
# Checks for phase 01 task 06 (R1.2, R1.3, R1.5, N3.1).
# Run from the repo root: bash tests/check-readme-notice.sh
# Exits non-zero if any check fails.
set -u
cd "$(dirname "$0")/.."

fail=0
pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }

readme=README.md
[ -f "$readme" ] || { bad "README.md exists"; exit 1; }

# R1.2: flow diagram. The main flow from docs/GLOSSARY.md must appear in a mermaid block.
grep -q '^```mermaid' "$readme" && pass "README has a mermaid flow diagram" || bad "README has a mermaid flow diagram"
flow=$(grep '^| Main flow |' docs/GLOSSARY.md | sed 's/^| Main flow | //; s/ |$//; s/(new window) //')
IFS='→' read -ra steps <<< "$flow"
prev=""
for s in "${steps[@]}"; do
  s=$(echo "$s" | xargs)
  [ -z "$s" ] && continue
  if [ -n "$prev" ]; then
    awk '/^```mermaid/{m=1;next} /^```/{m=0} m' "$readme" | grep -q -- "$prev.*-->.*$s" \
      && pass "flow edge $prev -> $s" || bad "flow edge $prev -> $s"
  fi
  prev="$s"
done

# R1.2: one row per planned skill. Skills are the R3-R14 capability titles in REQUIREMENTS.
skills=$(grep -E '^### R([3-9]|1[0-4]): ' docs/REQUIREMENTS.md | sed -E 's/^### R[0-9]+: ([a-z-]+).*/\1/')
[ "$(echo "$skills" | wc -l | xargs)" -eq 12 ] && pass "12 planned skills found in REQUIREMENTS" || bad "12 planned skills found in REQUIREMENTS"
for s in $skills; do
  # A skill row: | `name` | purpose | reads | writes |  (5 pipes at least)
  grep -E "^\| \`$s\` \|" "$readme" | awk -F'|' 'NF>=6' | grep -q . \
    && pass "skill row: $s" || bad "skill row: $s (purpose, reads, writes)"
done

# R1.2: one row per doc. Docs are the templates, minus the CONVENTIONS reference.
for t in templates/*.md; do
  d=$(basename "$t" .md)
  [ "$d" = CONVENTIONS ] && continue
  case "$d" in PHASE) d=phase.md ;; TASK) d='tasks/NN-slug.md' ;; FLOW) d='flows/<kind>-<slug>.md' ;; FLOWS-INDEX) d='flows/INDEX.md' ;; *) d="$d.md" ;; esac
  grep -F "| \`$d\`" "$readme" | grep -q . && pass "doc row: $d" || bad "doc row: $d"
done

# R1.5: Recommended with grill-me.
grep -iE 'recommended with.*grill-me' "$readme" | grep -q . && pass "Recommended with grill-me" || bad "Recommended with grill-me"

# R1.3: NOTICE section and license credit Matt Pocock under MIT.
awk '/^## NOTICE/{n=1;next} /^## /{n=0} n' "$readme" | grep -q 'Matt Pocock' && \
awk '/^## NOTICE/{n=1;next} /^## /{n=0} n' "$readme" | grep -q 'MIT' \
  && pass "README NOTICE credits Matt Pocock (MIT)" || bad "README NOTICE credits Matt Pocock (MIT)"
[ -f LICENSE ] && grep -q 'MIT License' LICENSE && grep -q 'Matt Pocock' LICENSE \
  && pass "LICENSE is MIT and credits Matt Pocock" || bad "LICENSE is MIT and credits Matt Pocock"

# N3.1: no personal names, home paths or emails in the pack (everything but docs/).
# N3.1's two exceptions (D1): the plugin name and the GitHub owner. Reported, not failed.
d1='budh''ilthi''jm-skills|time''budhil'
first='budh''il'; last='thi''jm'
pattern="$first|$last|/Users/|/home/|~/|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"
files=$(find . -type f -not -path './docs/*' -not -path './.git/*' -not -path './.git' -not -path './tests/*')
[ -n "$files" ] || { bad "N3.1: found pack files to grep"; exit 1; }
hits=$(grep -niIE "$pattern" $files 2>/dev/null)
# Classify each hit: drop the allowed owner name from the line, then see whether anything still matches.
rest="$first|$last|/users/|/home/|~/|@[a-z0-9-]+[.][a-z]"
classify() {
  awk -v n="$d1" -v r="$rest" -v want="$1" '{
    l = tolower($0); sub(/^[^:]*:[^:]*:/, "", l); gsub(n, "", l)
    o = (l ~ r); if ((want == "other") == o) print }'
}
d1hits=$(printf '%s\n' "$hits" | grep . | classify d1)
other=$(printf '%s\n' "$hits" | grep . | classify other)
if [ -n "$d1hits" ]; then
  printf 'INFO  plugin name / GitHub owner hits (allowed by N3.1, D1):\n'
  printf '%s\n' "$d1hits" | sed 's/^/        /'
fi
[ -z "$other" ] && pass "N3.1: no other names, home paths or emails in the pack" || { bad "N3.1 hits:"; printf '%s\n' "$other" | sed 's/^/        /'; }

exit $fail
