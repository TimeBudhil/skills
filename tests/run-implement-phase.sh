#!/usr/bin/env bash
# Runs implement-phase headless on a fresh fixture, only this plugin loaded.
# Then check with tests/check-implement-phase.py <fixture> <mode> <log...> (phase 04 tasks 02-04, 06).
# Usage: bash tests/run-implement-phase.sh <plugin-root> <fixture-dir> "<args after /implement-phase>" [fixture options...]
# With RUN_ONLY=1 the fixture is reused (for a second, concurrent window).
# With MODEL=<name> the orchestrating session starts on that model.
W=$1; F=$2; ARGS=$3; shift 3
if [ -z "${RUN_ONLY:-}" ]; then
  rm -rf "$F"; bash "$W/tests/make-implement-phase-fixture.sh" "$F" "$@" >/dev/null || exit 1
fi
LOG=${LOG:-$F.log}
cd "$F" || exit 1
claude -p ${MODEL:+--model "$MODEL"} --setting-sources project --plugin-dir "$W" --add-dir "$W" \
  --output-format stream-json --verbose --allowedTools "Bash,Read,Edit,Write,Skill,Glob,Grep,Agent,SendMessage" -- \
  "/budhilthijm-skills:implement-phase $ARGS

Answer any question yourself with the recommended option; no decision is unrecorded here." > "$LOG" 2>&1
echo "exit=$?"; grep "\"type\":\"result\"" "$LOG" | tail -1 | python3 -c "import json,sys; print(json.loads(sys.stdin.read())[\"result\"])"
