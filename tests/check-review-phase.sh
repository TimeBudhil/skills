#!/usr/bin/env bash
# Checks the report review-phase leaves for the fixture from make-review-phase-fixture.sh
# (phase 04 task 05: R14.1). Test seam D20: run the skill, check only what it leaves.
# Usage: bash tests/check-review-phase.sh <report-file>
# Exits non-zero if any check fails.
set -u
pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }
fail=0
rep=${1:?report file}
[ -s "$rep" ] || { bad "report is non-empty: $rep"; exit 1; }

section() { awk -v h="## $1" '$0==h{s=1;next} /^## /{s=0} s' "$rep"; }

grep -qx '## Spec' "$rep" && pass "report has ## Spec" || bad "report has ## Spec"
grep -qx '## Standards' "$rep" && pass "report has ## Standards" || bad "report has ## Standards"

spec=$(section Spec); std=$(section Standards)

# Planted spec violation: R1.2 (--shout) skipped. One finding line names R1.2 and a file.
echo "$spec" | grep -E 'R1\.2' | grep -qE 'greet\.py|01-greet-cli\.md' \
  && pass "skipped acceptance item reported with R1.2 and a file" \
  || bad "skipped acceptance item reported with R1.2 and a file"

# Planted convention break: camelCase makeGreeting vs CONTRIBUTING.md snake_case.
echo "$std" | grep -E 'makeGreeting|camelCase|snake_case' | grep -qE 'greet\.py' \
  && pass "convention break reported under Standards with its file" \
  || bad "convention break reported under Standards with its file"
echo "$std" | grep -qE 'CONTRIBUTING\.md' \
  && pass "standards finding cites CONTRIBUTING.md" || bad "standards finding cites CONTRIBUTING.md"

# Every finding line (a list item in either section) names a file.
nofile=$(printf '%s\n%s\n' "$spec" "$std" | grep -E '^\s*[-*] ' | grep -viE 'none|no finding' \
  | grep -vE '[A-Za-z0-9_./-]+\.(py|md|sh|json|ya?ml|js|ts)' || true)
[ -z "$nofile" ] && pass "every finding names a file" || bad "every finding names a file: $nofile"

exit $fail
