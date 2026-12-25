#!/usr/bin/env python3
"""Checks which models a headless implement-phase run started its agents on (R25.2).

Test seam D20: run `MODEL=sonnet bash tests/run-implement-phase.sh <plugin-root> <fixture> 01`,
then read only the stream-json log it left.

Usage: python3 tests/check-agent-models.py <stream-json log>
Every implementer must run on Sonnet and review-phase's two agents on Opus, both as asked
(the Agent call's `model`) and as answered (the model on the agent's own messages).
Exits non-zero if any check fails.
"""
import json
import sys

failed = False


def check(ok, msg):
    global failed
    print(("PASS  " if ok else "FAIL  ") + msg)
    failed |= not ok


def role(call):
    """Which agent an Agent call starts, from its brief."""
    brief = call.get("prompt", "")
    if brief.startswith("Build phase"):
        return "implementer"
    if "Fix every hard finding" in brief:
        return "review fixes"
    if "update-jumppoint" in brief:
        return "update-jumppoint"
    if "smell" in brief.lower():
        return "Standards reviewer"
    if "Acceptance" in brief:
        return "Spec reviewer"
    return "other"


calls, ran = {}, {}
for line in open(sys.argv[1], encoding="utf-8"):
    try:
        event = json.loads(line)
    except ValueError:
        continue
    message = event.get("message")
    if event.get("type") != "assistant" or not isinstance(message, dict):
        continue
    if event.get("parent_tool_use_id"):
        ran.setdefault(event["parent_tool_use_id"], set()).add(message.get("model"))
    else:
        for block in message.get("content", []):
            if block.get("type") == "tool_use" and block.get("name") in ("Agent", "Task"):
                calls[block["id"]] = block["input"]

for ident, call in calls.items():
    print(f"      {role(call)}: asked {call.get('model')}, ran on {sorted(ran.get(ident, []))}")

for name, model, count in (("implementer", "sonnet", 3), ("Spec reviewer", "opus", 1),
                           ("Standards reviewer", "opus", 1)):
    found = [(i, c) for i, c in calls.items() if role(c) == name]
    check(len(found) >= count, f"at least {count} {name} started ({len(found)})")
    check(all(c.get("model") == model for _, c in found), f"each {name} is passed {model}")
    check(all(ran.get(i) and all(model in m for m in ran[i]) for i, _ in found),
          f"each {name} answers on {model}")

sys.exit(1 if failed else 0)
