---
name: to-flows
description: Write or update one flow file, docs/flows/<kind>-<slug>.md, from the FLOW template (an F-id and numbered F-steps that each name the R or D ids they rely on), and its line in docs/flows/INDEX.md, from the user's description, a wireframe or a prototype. Runs alone or in a subagent from a brief (grill-requirements sends one), asking nothing when the brief settles the flow. Use when the user runs /to-flows, or asks to write, document, map, add or change a user flow, dev flow or other flow.
---

# To flows

to-flows turns a flow the user has in mind into a flow file under `docs/flows/` and keeps `docs/flows/INDEX.md` in step with it (D36, D38). Its formats are `${CLAUDE_PLUGIN_ROOT}/templates/FLOW.md` and `${CLAUDE_PLUGIN_ROOT}/templates/FLOWS-INDEX.md`; the F prefix and layout are `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § IDs and § Layout. Read both templates before writing. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.

IDs and the final check come from one read-only script:

```bash
F="${CLAUDE_PLUGIN_ROOT}/skills/to-flows/scripts/flows.py"
python3 "$F" next docs              # next free flow ID: F<n>
python3 "$F" next-step docs F<n>    # next free step of that flow: F<n>.<m>
python3 "$F" check docs             # every flow file and INDEX.md against the templates
```

`check` prints `ok: <k> flows`, or one `problem:` line each and exits 1. Exit 2 is a refusal (no docs folder, unknown flow): show it.

## Two ways in

- **Alone:** the user runs `/to-flows` with a description of one flow, a wireframe (a Figma link or a `prototypes/<slug>/` folder) or a prototype (its `prototypes/<slug>/` folder). One flow per run. Ask only what the input leaves open, one question at a time (with `AskUserQuestion` if it's available); if the user answers a question with `/huh`, `/wait-what` or `?`, follow CONVENTIONS § Free-text answers.
- **From a brief:** a caller (grill-requirements, by D38) starts to-flows in a subagent with a brief. Run from a brief, it never asks a question: the user isn't there. The brief lists one or more flows, each as:

  ```text
  - new | update F<n>: <flow name> · kind <user|dev|word> · trigger <one line>
    steps: <action> (<R/D ids>); <action> (<R/D ids>); ...
    end state: <one line> · purpose: <one clause for INDEX>
  ```

  Write every flow the brief settles. A flow it leaves without a trigger, steps or end state isn't written; name it in the reply. A step with no id to cite takes the closest R-id the brief or REQUIREMENTS gives, or is cut (FLOW template).

## The docs you read

- **docs/flows/INDEX.md:** whole, to find the existing flows (and whether the flow is new or an update).
- **The flow file being updated:** whole. No other flow file.
- **REQUIREMENTS:** only the R and D ids the steps cite, by grep (`grep -nE '^\| R3\.2 \||^- \*\*D4[:*]' docs/REQUIREMENTS.md`), to confirm each exists and isn't retired. Never read it whole.
- **GLOSSARY:** whole, so step wording uses the project's terms.
- **The source:** the user's description, the wireframe's screens or the prototype's folder, only as far as the flow needs.

## Steps

1. **Take the input.** Note the mode (alone or from a brief) and, for each flow, whether it's new or an update of an F-id INDEX lists. Done when every flow to write is named, with new or `update F<n>`.
2. **Read.** Read the docs above. If `docs/flows/INDEX.md` is missing, write it from the FLOWS-INDEX template with `_None._` first. Done when INDEX exists and each updated flow's file is in front of you.
3. **Settle each flow.** Fix its name, kind, trigger, steps (one action each, with the R or D ids it relies on) and end state, and a purpose for INDEX. Grep each cited id; a missing or retired id isn't cited (alone, ask which to use; from a brief, take the closest live one or cut the step). Alone, ask the user only what's still open; from a brief, ask nothing. Done when every field of every flow is settled, or (from a brief) the flow is set aside to name in the reply.
4. **Take the IDs.** A new flow takes `next` (run it again after writing each new flow, so two new flows never share an F-id); its steps are `F<n>.1` up. An update keeps its F-id and the numbers of the steps it keeps: edit those in place, turn a dropped step's line into `_Retired YYYY-MM-DD._`, and give each new step `next-step`. Never renumber. Done when every flow and step has its ID.
5. **Write.** Write each flow file at `docs/flows/<kind>-<slug>.md` from the FLOW template (fixed headings, `_Last updated_` today). In INDEX, add or update the flow's line in the template's format, keep the lines sorted by F-id, replace `_None._` with the first line, and bump `_Last updated_`. Done when every settled flow has its file and its INDEX line.
6. **Check.** Run `check` and fix every `problem:` line, then grep one step of each flow (`grep -rn 'F<n>.<m>' docs/`). Done when `check` prints `ok` and each grep finds its step.
7. **Report.** Alone: each flow's F-id, file and step count, and any id you didn't cite. From a brief: reply with exactly one line, `flows: F<n> <file>[, F<n> <file> ...]`, then `; not written: <names>` when a flow was set aside, or the error. That line is your whole final message, with no text before or after it. Done when the caller has that report.
8. **Offer JUMPPOINT.** Alone only: follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Offer protocol. From a brief, skip this step: the calling window owns JUMPPOINT. Done when the user answered and, on a yes, update-jumppoint has run, or the run was from a brief.

## Rules

- **One flow per file, one INDEX line per flow,** written in the same change.
- **F-ids are never renumbered or reused.** A new flow's ID comes from `next`, which counts every flow file and HISTORY.
- **Every step names the R or D ids it relies on.** No invented ids: each cited id greps to a live row or line.
- **to-flows writes only `docs/flows/`.** REQUIREMENTS, HISTORY and JUMPPOINT stay as they were; a missing requirement goes back to the user (or the caller) as a gap, not a new row.
