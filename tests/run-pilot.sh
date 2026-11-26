#!/usr/bin/env bash
# Pilot (phase 05 task 05): headless runs on a scratch copy of a real project, only this plugin loaded.
# Never point it at the real repo: <copy> must be a throwaway copy (R12.3).
#
# Usage: bash tests/run-pilot.sh <plugin-root> restructure <copy>   # keeps <copy>.before and <copy>.restructured
#        bash tests/run-pilot.sh <plugin-root> grill <copy>         # grill-requirements, gap-fill mode
#        bash tests/run-pilot.sh <plugin-root> to-tasks <copy> <NN> # tasks for phase NN (only if a phase has none)
#        bash tests/run-pilot.sh <plugin-root> gather <copy>        # fresh-window test (tests/check-gather-jumppoint.py)
# Each run leaves <copy>.<step>.log (stream-json) and commits what it wrote in <copy>, so the next
# step starts from a clean tree. Checks are separate: tests/check-restructure.py, tests/check-pilot.py.
W=$1; STEP=$2; F=$3
[ -d "$F/.git" ] || { echo "no git repo at $F"; exit 1; }
case "$F" in *japanese-dictionary-services*) echo "refusing: $F looks like the real repo"; exit 1;; esac
LOG="$F.$STEP.log"
ANSWERS="Ask every question the skill asks, in the place it asks it (the user reads the transcript afterwards), then take the recommended option for it. This folder is a throwaway copy, so going on is fine wherever the skill asks whether to go on."
run() {
  (cd "$F" && claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
    --output-format stream-json --verbose \
    --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep,Task,Agent,AskUserQuestion" -- "$1") > "$LOG" 2>&1
  echo "exit=$?"
  grep '"type":"result"' "$LOG" | tail -1 | python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["result"])'
}
commit() { (cd "$F" && git add -A && git -c user.name=pilot -c user.email=pilot@example.invalid commit -qm "pilot: $STEP" || true); }
case "$STEP" in
  restructure)
    rm -rf "$F.before"; cp -R "$F" "$F.before"
    run "/budhil-thijm-skills:restructure

$ANSWERS The user's answers: approve the mapping you propose as is. When asked which mode to run grill-requirements in, the answer is gap-fill, but don't start grill-requirements in this run (the user runs it next, in its own window). When asked whether to update JUMPPOINT now, the answer is no."
    commit; rm -rf "$F.restructured"; cp -R "$F" "$F.restructured" ;;
  grill)
    run "/budhil-thijm-skills:grill-requirements

Run in gap-fill mode: the docs were just migrated by restructure. $ANSWERS For every interview question, the user's answer is the option you mark recommended. When asked whether to update JUMPPOINT now, the answer is yes."
    commit ;;
  to-tasks)
    run "/budhil-thijm-skills:to-tasks $4

$ANSWERS Approve the breakdown you propose as is. When asked whether to update JUMPPOINT now, the answer is yes."
    commit ;;
  gather)
    run "/budhil-thijm-skills:gather-jumppoint

Name the next phase, its open tasks and the R-ids each covers."
    python3 "$W/tests/check-gather-jumppoint.py" "$F" "$LOG" ;;
  *) echo "unknown step $STEP"; exit 2 ;;
esac
