#!/usr/bin/env bash
# Two headless runs of update-jumppoint playing the subagent of the two-step relay (phase 06
# task 06: R9.4, D48), on a fixture from tests/make-jumppoint-relay-fixture.sh.
# Run 1 gets the offer protocol's brief and must reply with its proposal only. Run 2 resumes the
# same session with a user answer that differs from the proposal, and must write JUMPPOINT with it.
# Usage: bash tests/run-jumppoint-relay.sh <plugin-root> <fixture>
# Leaves <fixture>.run1.log and <fixture>.run2.log (stream-json); checks with check-jumppoint-relay.py.
set -u
W=$(cd "${1:?plugin root}" && pwd); F=$(cd "${2:?fixture}" && pwd)
[ -f "$F/docs/PLAN.md" ] || { echo "no fixture at $F"; exit 1; }
ANSWER="Run grill-requirements to add an export feature before phase 02"
claude_run() {  # $1 log, rest: extra args
  local log=$1; shift
  (cd "$F" && claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
    --output-format stream-json --verbose \
    --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep" "$@") > "$log" 2>&1
}
claude_run "$F.run1.log" -- "You are the subagent of CONVENTIONS § Offer protocol, started by a writing skill. Your brief: Run the update-jumppoint skill (/budhilthijm-skills:update-jumppoint) on this project's docs/ as the offer protocol's relay: reply first with only your proposed next step, then wait for my answer. Write JUMPPOINT with my answer and reply with exactly one line: the file's line count and the next step it names, or the error."
python3 "$W/tests/check-jumppoint-relay.py" proposal "$F.run1.log" "$F/docs"; r1=$?
SID=$(grep '"type":"result"' "$F.run1.log" | tail -1 | python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["session_id"])')
claude_run "$F.run2.log" --resume "$SID" -- "The user's next step: $ANSWER."
python3 "$W/tests/check-jumppoint-relay.py" written "$F/docs" "export feature" "to-phase-doc"; r2=$?
grep '"type":"result"' "$F.run2.log" | tail -1 | python3 -c 'import json,sys; print("run 2 reply:", json.loads(sys.stdin.read())["result"])'
exit $((r1 || r2))
