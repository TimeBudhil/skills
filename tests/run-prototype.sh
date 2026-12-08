#!/usr/bin/env bash
# Runs prototype headless on a fresh fixture, only this plugin loaded, then checks what it left.
# Usage: bash tests/run-prototype.sh <plugin-root> <fixture-dir>
# Leaves <fixture-dir>.before (copy taken before the run) and <fixture-dir>.log (stream-json).
W=$1; F=$2
rm -rf "$F" "$F.before"
bash "$W/tests/make-prototype-fixture.sh" "$F" >/dev/null || exit 1
cp -R "$F" "$F.before"
LOG=${LOG:-$F.log}
cd "$F" || exit 1
claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep" -- \
  "/budhilthijm-skills:prototype Does our task state model feel right? Tasks move between open, done and archived. Can an archived task be reopened directly, or must it go back to done first?

The user is not reachable during the run, so here are their answers in advance. Use the logic branch. Build the demo, then treat it as handed over: the user has clicked through it and decided that an archived task can only be restored to done, never reopened directly. That settles a choice. Don't fold anything into real code (there is none). When asked whether to update JUMPPOINT now, the answer is no." > "$LOG" 2>&1
echo "exit=$?"; grep "\"type\":\"result\"" "$LOG" | tail -1 | python3 -c "import json,sys; print(json.loads(sys.stdin.read())[\"result\"])"
python3 "$W/tests/check-prototype.py" "$F.before" "$F" --settled
