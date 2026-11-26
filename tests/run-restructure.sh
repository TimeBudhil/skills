#!/usr/bin/env bash
# Runs restructure headless on a fresh fixture, only this plugin loaded, then checks the docs it left.
# Usage: bash tests/run-restructure.sh <plugin-root> <fixture-dir>
# Leaves <fixture-dir>.before (copy taken before the run) and <fixture-dir>.log (stream-json).
W=$1; F=$2
rm -rf "$F" "$F.before"
bash "$W/tests/make-restructure-fixture.sh" "$F" >/dev/null || exit 1
cp -R "$F" "$F.before"
LOG=${LOG:-$F.log}
cd "$F" || exit 1
claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep" -- \
  "/budhil-thijm-skills:restructure

Approve the mapping you propose as is (the user approves it). When asked whether to update JUMPPOINT now, the answer is no." > "$LOG" 2>&1
echo "exit=$?"; grep "\"type\":\"result\"" "$LOG" | tail -1 | python3 -c "import json,sys; print(json.loads(sys.stdin.read())[\"result\"])"
python3 "$W/tests/check-restructure.py" "$F.before" "$F" --templates "$W/templates" \
  --sources notes/requirements.md docs/roadmap.md docs/meeting-notes.md
