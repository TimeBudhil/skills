#!/usr/bin/env bash
# Checks for phase 04 task 01 (R13.1, N3.2): the pack's tdd skill.
# Test seam D20: run the skill on a fixture, then check only what it leaves (here: commits).
#
# Usage:
#   bash tests/check-tdd.sh                                   # static checks on skills/tdd only
#   bash tests/check-tdd.sh <fixture-root> "<test cmd>" <seam-token>
#     After the skill has built one task in <fixture-root> (a git repo):
#     - HEAD's commit adds or changes a test file,
#     - <test cmd> fails with HEAD's tests on the parent commit's code, and passes on HEAD,
#     - every changed test file mentions <seam-token> (the phase doc's seam, e.g. the CLI name).
# Exits non-zero if any check fails.
set -u
cd "$(dirname "$0")/.."

fail=0
pass() { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; fail=1; }

# --- Static: the skill exists, names its source, and depends on nothing outside the pack (N3.2).
s=skills/tdd/SKILL.md
if [ -f "$s" ]; then
  pass "skills/tdd/SKILL.md exists"
  grep -qE '^name: tdd$' "$s" && pass "frontmatter name is tdd" || bad "frontmatter name is tdd"
  grep -m1 -E "^_(Recreated|Adapted) from Matt Pocock's \`tdd\` skill \(MIT" "$s" >/dev/null \
    && pass "names its Pocock source near the top (R1.3)" || bad "names its Pocock source near the top (R1.3)"
  pack=$(ls skills | tr '\n' ' ')
  # Every skill the tdd files name as a Skill-tool target or `/name` must be a pack skill.
  refs=$(grep -ohE '(Skill tool with "?[a-z:-]+"?|`/[a-z-]+`|`[a-z-]+` skill)' skills/tdd/*.md \
        | sed -E 's/.*with "?([a-z:-]+)"?/\1/; s/`\/?([a-z-]+)`( skill)?/\1/' | sort -u)
  outside=""
  for r in $refs; do
    [ "$r" = wait-what ] && continue  # a free-text answer token (CONVENTIONS § Free-text answers), not a skill
    case " $pack " in *" ${r#skills:} "*) ;; *) outside="$outside $r" ;; esac
  done
  [ -z "$outside" ] && pass "names only pack skills (N3.2)" || bad "names skills outside the pack (N3.2):$outside"
  # Outside names Pocock's tdd points to; allowed only on the source line.
  hits=$(grep -iE 'mattpocock|codebase-design|code-review' skills/tdd/*.md | grep -vE "(Recreated|Adapted) from Matt Pocock")
  [ -z "$hits" ] && pass "no outside plugin or skill named (N3.2)" || bad "outside plugin or skill named (N3.2): $hits"
  grep -qi 'seam' "$s" && grep -q 'phase.md' "$s" \
    && pass "takes its seam from the phase doc" || bad "takes its seam from the phase doc"
else
  bad "skills/tdd/SKILL.md exists"
fi

[ $# -eq 0 ] && exit $fail

# --- Fixture: the commit the skill left.
root=${1:?fixture root}; cmd=${2:?test command}; token=${3:?seam token}
git -C "$root" rev-parse HEAD~1 >/dev/null 2>&1 || { bad "fixture has a parent commit"; exit 1; }
tests=$(git -C "$root" diff --name-only HEAD~1 HEAD | grep -iE '(^|/)(test[s]?/|test_|.*_test\.|.*\.test\.|.*\.spec\.)' )
[ -n "$tests" ] && pass "HEAD commit adds or changes tests: $(echo $tests)" || { bad "HEAD commit adds or changes tests"; exit 1; }

( cd "$root" && bash -c "$cmd" ) >/dev/null 2>&1 && pass "tests pass on HEAD" || bad "tests pass on HEAD"

tmp=$(mktemp -d)
git -C "$root" worktree add -q --detach "$tmp/parent" HEAD~1
for t in $tests; do mkdir -p "$tmp/parent/$(dirname "$t")"; git -C "$root" show "HEAD:$t" > "$tmp/parent/$t"; done
( cd "$tmp/parent" && bash -c "$cmd" ) >/dev/null 2>&1 \
  && bad "HEAD's tests fail on the parent commit's code (red before green)" \
  || pass "HEAD's tests fail on the parent commit's code (red before green)"
git -C "$root" worktree remove --force "$tmp/parent"; rm -rf "$tmp"

for t in $tests; do
  grep -q -- "$token" "$root/$t" && pass "$t goes through the seam ($token)" || bad "$t goes through the seam ($token)"
done

exit $fail
