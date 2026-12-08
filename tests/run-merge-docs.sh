#!/usr/bin/env bash
# One headless merge-docs run on the --nonstandard two-set fixture (phase 06 task 17: R19.1,
# R19.2, R19.5, D51), only this plugin loaded. Checks the docs it left and its transcript.
# Usage: bash tests/run-merge-docs.sh <plugin-root> <fixture-dir>
# Leaves <fixture-dir>.before and <fixture-dir>.log (stream-json).
set -u
W=$(cd "${1:?plugin root}" && pwd); F=${2:?fixture dir}
rm -rf "$F" "$F.before"
bash "$W/tests/make-merge-docs-fixture.sh" "$F" --nonstandard >/dev/null || exit 1
F=$(cd "$F" && pwd)
cp -R "$F" "$F.before"
PROMPT="/budhilthijm-skills:merge-docs backend/docs and frontend/docs

Ask every question the skill asks, in the place it asks it, as text (the user reads the transcript afterwards), then take these answers. The user's answers: restructure frontend first: yes; approve restructure's mapping as you propose it. Live phases: renumber them with their branches. JUMPPOINT: go on. The set that keeps its IDs: backend/docs. Each clashing GLOSSARY term: keep the backend meaning. Update JUMPPOINT now: no."
(cd "$F" && claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep" -- "$PROMPT") > "$F.log" 2>&1
echo "exit=$?"
grep '"type":"result"' "$F.log" | tail -1 | python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["result"])'
python3 "$W/tests/check-merge-docs.py" "$F" "$F.log" --plugin "$W"
