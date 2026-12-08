#!/usr/bin/env bash
# Headless grill-requirements runs for phase 06 task 04 (R3.5, R21.2, R21.4), D20 seam.
# Usage: bash tests/run-grill-merge-flows.sh <plugin-root> flows   <empty-dir>   # one named flow, push + PR
#        bash tests/run-grill-merge-flows.sh <plugin-root> noflows <empty-dir>   # no flows, default merge mode
#        bash tests/run-grill-merge-flows.sh <plugin-root> rerun   <dir> <from>  # copy of a finished run, decision present
# Leaves <dir>.log (stream-json) and runs tests/check-grill-merge-flows.py on it.
set -u
W=$(cd "${1:?plugin root}" && pwd); STEP=${2:?step}; F=${3:?dir}
case "$STEP" in
  rerun) rm -rf "$F"; cp -R "${4:?from}" "$F" ;;
  *) [ -e "$F" ] && [ -n "$(ls -A "$F")" ] && { echo "not empty: $F"; exit 1; }; mkdir -p "$F" ;;
esac
F=$(cd "$F" && pwd); LOG="$F.log"
PROJECT="The project: 'tick', a single-user command-line todo list in Python, stored in one JSON file in the user's home folder. Commands: \`tick add <text>\` adds a todo and prints its id; \`tick list\` lists open todos. No accounts, no sync, no GUI. Solo developer, no deadline."
ANSWERS="Nobody can answer AskUserQuestion in this run, so don't call it: write each question as text in the place the skill asks it (the user reads the transcript afterwards), then take the answer given here, or else the option you mark recommended."
run() {
  (cd "$F" && claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
    --output-format stream-json --verbose \
    --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep,Task,Agent" -- "$1") > "$LOG" 2>&1
  echo "exit=$?"
  grep '"type":"result"' "$LOG" | tail -1 | python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["result"][-600:])'
}
C="python3 $W/tests/check-grill-merge-flows.py"
case "$STEP" in
  flows)
    run "/budhilthijm-skills:grill-requirements

$PROJECT $ANSWERS The user's answers: merge mode: push + PR. Flows: exactly one, a user flow 'add a todo': trigger: the user runs \`tick add <text>\`; steps: tick checks the text isn't empty, saves the todo to the JSON file, prints its id; end state: the todo is saved and shows in \`tick list\`. When asked whether to update JUMPPOINT now, the answer is no."
    $C merge "$F/docs"; a=$?; $C flows "$LOG" "$F/docs" 1 "$W"; b=$?; exit $((a || b)) ;;
  noflows)
    run "/budhilthijm-skills:grill-requirements

$PROJECT $ANSWERS The user's answers: flows: none. When asked whether to update JUMPPOINT now, the answer is no."
    $C merge "$F/docs"; a=$?; $C none "$F/docs"; b=$?; exit $((a || b)) ;;
  rerun)
    run "/budhilthijm-skills:grill-requirements

Update this project's requirements. $ANSWERS The user's answers: add \`tick done <id>\`, which marks a todo done so it leaves \`tick list\`; an unknown id prints an error. Flows: no flow changes and no new flows. When asked whether to update JUMPPOINT now, the answer is no."
    $C rerun "$LOG" "$F/docs" ;;
esac
