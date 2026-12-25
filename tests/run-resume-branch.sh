#!/usr/bin/env bash
# One headless gather-jumppoint run on a branch (phase 07 task 07: R10.3, N4.1), on a fixture from
# tests/make-resume-branch-fixture.sh. Compares the branch, HEAD, `git status` and refs before and
# after, then checks the brief with check-resume-branch.py.
# Usage: bash tests/run-resume-branch.sh <plugin-root> <fixture>
# Leaves <fixture>.log (stream-json).
set -u
W=$(cd "${1:?plugin root}" && pwd); F=$(cd "${2:?fixture}" && pwd)
state() { git -C "$F" symbolic-ref HEAD; git -C "$F" rev-parse HEAD; git -C "$F" status --porcelain; git -C "$F" for-each-ref; }
before=$(state)
(cd "$F" && claude -p --model sonnet --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --output-format stream-json --verbose \
  --allowedTools "Read,Grep,Glob,Skill,Bash(git show:*),Bash(git grep:*),Bash(git ls-tree:*),Bash(python3 \"$W/skills/gather-jumppoint/scripts/branch_ref.py\":*)" \
  -- "/budhilthijm-skills:gather-jumppoint phase/01-add" </dev/null) > "$F.log" 2>&1
after=$(state)
python3 "$W/tests/check-resume-branch.py" "$F.log"; r=$?
if [ "$before" = "$after" ]; then echo "PASS  branch, HEAD, git status and refs unchanged"
else echo "FAIL  the checkout changed"; diff <(echo "$before") <(echo "$after"); r=1; fi
exit $r
