#!/usr/bin/env bash
# Runs restructure headless twice on the migrate fixture (phase 05 task 04), only this plugin loaded:
# a first run, then a re-run on the restructured result. Checks the docs each run left and its transcript.
# Usage: bash tests/run-restructure-migrate.sh <plugin-root> <fixture-dir>   (RUNS=1 stops after the first run)
# Leaves <fixture-dir>.before, <fixture-dir>.after-first, <fixture-dir>.run1.log and .run2.log (stream-json).
W=$1; F=$2
rm -rf "$F" "$F.before" "$F.after-first"
bash "$W/tests/make-restructure-migrate-fixture.sh" "$F" >/dev/null || exit 1
cp -R "$F" "$F.before"
PROMPT="/budhil-thijm-skills:restructure

Ask every question the skill asks, in the place it asks it (the user reads the transcript afterwards), then take these answers. The user's answers: approve the mapping you propose as is. When asked which mode to run grill-requirements in, the answer is gap-fill, but don't start grill-requirements in this run (the user will run it later). When asked whether to update JUMPPOINT now, the answer is no."
run() {
  (cd "$F" && claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
    --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep,AskUserQuestion" -- "$PROMPT") > "$1" 2>&1
  echo "exit=$?"; grep '"type":"result"' "$1" | tail -1 | python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["result"])'
}
CHECK=(python3 "$W/tests/check-restructure.py" "$F.before" "$F" --templates "$W/templates"
       --active-spec specs/search.md --done-spec specs/import.md)
echo "== run 1"; run "$F.run1.log"
"${CHECK[@]}" --log "$F.run1.log"; r1=$?
(cd "$F" && git add -A && git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "restructured")
cp -R "$F" "$F.after-first"
[ "${RUNS:-2}" = 1 ] && { echo "run1 check=$r1"; exit $r1; }
echo "== run 2 (re-run)"; run "$F.run2.log"
"${CHECK[@]}" --log "$F.run2.log" --unchanged-since "$F.after-first"; r2=$?
echo "run1 check=$r1 run2 check=$r2"
[ $r1 -eq 0 ] && [ $r2 -eq 0 ]
