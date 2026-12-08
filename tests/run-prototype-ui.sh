#!/usr/bin/env bash
# Runs prototype's UI branch headless on a fresh web fixture, only this plugin loaded, then checks
# what it left (phase 06 task 14: R16.4, N1.6). The answers are given in advance; the prompt never
# names VISUAL-IDENTITY, so the offer has to come from the skill.
# Usage: bash tests/run-prototype-ui.sh <plugin-root> <fixture-dir>
# Leaves <fixture-dir>.before (copy taken before the run) and <fixture-dir>.log (stream-json).
W=$1; F=$2
rm -rf "$F" "$F.before"
bash "$W/tests/make-prototype-fixture.sh" "$F" --web >/dev/null || exit 1
cp -R "$F" "$F.before"
LOG=${LOG:-$F.log}
cd "$F" || exit 1
claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep" -- \
  "/budhilthijm-skills:prototype What should the task list page look like? Today app/index.html is a bare list of open, done and archived tasks.

The user is not reachable during the run, so here are their answers in advance. Use the UI branch with three variants. Don't start a server. Build the variants, then treat them as handed over: the user flipped through them and picked variant B as is. That settles a choice. Don't fold anything into real code. The run settled no flow. For each question the skill tells you to ask, write the question out in your reply, then take the answer from here: if asked whether to record the picked look in a doc, the answer is yes; if asked whether to write a flow, no; when asked whether to update JUMPPOINT now, no." > "$LOG" 2>&1
echo "exit=$?"; grep "\"type\":\"result\"" "$LOG" | tail -1 | python3 -c "import json,sys; print(json.loads(sys.stdin.read())[\"result\"])"
python3 "$W/tests/check-prototype.py" "$F.before" "$F" --settled --visual-identity "$LOG"
