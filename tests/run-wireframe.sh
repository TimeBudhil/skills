#!/usr/bin/env bash
# Runs wireframe headless on a fresh fixture, only this plugin loaded and no MCP servers
# (so no Figma tools: the HTML fallback), then checks what it left.
# Usage: bash tests/run-wireframe.sh <plugin-root> <fixture-dir>
# Leaves <fixture-dir>.before (copy taken before the run) and <fixture-dir>.log (stream-json).
W=$1; F=$2
rm -rf "$F" "$F.before"
bash "$W/tests/make-wireframe-fixture.sh" "$F" >/dev/null || exit 1
cp -R "$F" "$F.before"
LOG=${LOG:-$F.log}
cd "$F" || exit 1
claude -p --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --strict-mcp-config --mcp-config '{"mcpServers":{}}' \
  --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep" -- \
  "/budhilthijm-skills:wireframe Wireframe two flows: Add a task (task list -> add form -> task list) and Edit a task (task list -> task detail -> edit form -> task detail).

The user is not reachable during the run, so here are their answers in advance. Build the wireframe, then treat it as handed over: the user clicked through it and accepts both flows as drawn, so both are settled. When offered to-flows, the answer is no. When offered grill-requirements, the answer is no. When asked whether to update JUMPPOINT now, the answer is no." > "$LOG" 2>&1
echo "exit=$?"; grep "\"type\":\"result\"" "$LOG" | tail -1 | python3 -c "import json,sys; print(json.loads(sys.stdin.read())[\"result\"])"
grep -o '"tools":\[[^]]*\]' "$LOG" | head -1 | grep -qi figma && echo "WARN: a Figma tool was loaded" || echo "no Figma tools loaded"
python3 "$W/tests/check-wireframe.py" "$F.before" "$F"
