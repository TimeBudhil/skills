# Conventions

Shared rules for every doc the pack writes. Templates and skills point here and never restate these rules. JUMPPOINT's read and update rules are generated from this file (D7).

## Layout

- Every doc lives in the project's `docs/` folder, with an UPPERCASE name: `docs/JUMPPOINT.md`, `docs/REQUIREMENTS.md`, `docs/PLAN.md`, `docs/GLOSSARY.md`, `docs/HISTORY.md`.
- Each phase has a folder `docs/phases/NN-slug/` holding `phase.md`, and its tasks in `docs/phases/NN-slug/tasks/NN-slug.md`.
- Flows live one per file in `docs/flows/<kind>-<slug>.md`, listed in `docs/flows/INDEX.md`, which is always written (D36).
- `NN` is two digits. `slug` is lowercase words joined by hyphens.
- Each doc's format is its template in this folder (`templates/<DOC>.md`). A skill writes a doc only from its template.

## IDs

| Prefix | Means | Lives in | Children |
|---|---|---|---|
| `R` | In-Scope capability | REQUIREMENTS | `R1.1`, `R1.2`, …: one testable behaviour each |
| `N` | Non-functional area | REQUIREMENTS | `N1.1`, …: one measurable quality bar each |
| `S` | Stretch item | REQUIREMENTS | none |
| `X` | Out-of-Scope item | REQUIREMENTS | none |
| `D` | Decision | REQUIREMENTS (one line); its why in HISTORY | none |
| `O` | Open question | REQUIREMENTS | none |
| phase `NN` | A phase | PLAN, `docs/phases/NN-slug/` | Matches its PLAN number |
| task `NN` | A task within one phase | `docs/phases/NN-slug/tasks/` | Numbered within its phase |
| `F` | Flow | `docs/flows/<kind>-<slug>.md`, one flow per file | `F1.1`, `F1.2`, …: one step each; F-ids are unique across all flow files (D37) |

- **Never renumber, never reuse.** An ID keeps its number for life, even when items around it move or go.
- **Next free ID:** one more than the highest ever used with that prefix (children: within their parent). Count retired IDs too: grep REQUIREMENTS and HISTORY for the prefix.
- **Retiring R, N, S, X or D:** the line or row stays where it is; its text becomes `_Retired YYYY-MM-DD: <reason, or the ID that replaces it>._` and its old text goes to HISTORY. Moving an item between buckets gives it a new ID in the new bucket and retires the old one.
- **Closing an O:** an answered or dropped open question is removed from REQUIREMENTS; its answer (often a new D) goes to HISTORY under the O-id. Its number is never reused.
- References between docs use the bare ID (`R3.2`, `D4`), so a grep for the ID finds every use.
- **merge-docs' exception** (D25): merging two doc sets is the one time IDs are renumbered. The moved set's IDs and phase numbers move to the next free ones above the kept set's, everywhere in that set, HISTORY included, and one HISTORY entry maps every old ID to its new one, so an old ID is still traced.

## Status tags

| Tag | Means |
|---|---|
| `⬜` | New: not started. |
| `🟡` | Partial: started, or working but short of the requirement. Add a short note on what's missing. |
| `🔵` | Built, not verified: the work is done but its acceptance check hasn't been run and passed. |
| `✅` | Verified: built, and its acceptance check ran and passed. |

- Every R and N row (capability and child), every task and every phase carries exactly one tag, written in backticks (`` `🔵` ``). S, X, D and O items carry none.
- Every project uses all four tags, including a new project in an empty folder (where everything starts `⬜`).
- **Roll-up** (a capability from its children, a phase from its tasks): `✅` if every child is `✅`; `⬜` if every child is `⬜`; `🔵` if every child is `🔵` or `✅`; otherwise `🟡`.
- **A retired row** keeps the tag it had when it was retired, frozen. Roll-up leaves it out: it is neither set by a task nor counted in its capability.

## HISTORY entries

HISTORY.md is append-only, newest at the bottom. A skill appends without reading the file. Each entry has this shape:

```markdown
## YYYY-MM-DD: <what happened> (<IDs touched>)

- **<ID>:** <what changed>. <why>. Rejected: <alternatives considered>.
- **<ID> old text:** <the text it replaced, when something was replaced>
```

- Every D-id has an entry line that starts with its `**<ID>`, so a grep for the ID finds its why. A revised decision gets a new entry, so the latest why is the last match.
- An entry is never edited after it's written. A later change gets a new entry.
- **merge-docs' exception** (D25): a merge rewrites the moved set's entries with their new IDs (§ IDs) and interleaves both sets' entries by date, so newest stays at the bottom; its ID-map entry comes last, with one line per renumbered ID, `- **<new ID>:** was <old ID> in <set>…`. For a renumbered D-id that map line is the last match; its why is the match before it.

## Archiving a phase

A phase is archived once every one of its tasks is `✅` (update-status reports "phase NN ready to archive"). implement-phase does it at the end of a phase; anyone archiving by hand follows the same steps, in this order:

1. **Write the HISTORY entry.** Append one entry in the shape above, headed `## YYYY-MM-DD: Phase NN <Name> archived (<R-ids closed>)`, with one line each for: the R-ids closed, the D-ids made or applied, notable choices that aren't D-ids, and the branch it was built on.
2. **Confirm it was written.** Grep HISTORY for that heading. If it isn't there, stop: the folder stays.
3. **Then delete the folder** `docs/phases/NN-slug/`, in the same commit as the HISTORY entry.
4. **Collapse PLAN.** Delete the phase's `## NN:` section; its Phases table row, at `✅`, is its one line (D17).

The phase's number is never reused. Anything that pointed into the deleted folder points to the HISTORY entry instead.

## AI-generated suggestions

Anything Claude came up with for the user to take or leave (a next step, a row's new wording, a mapping, a breakdown) is called an AI-generated suggestion wherever the user or a doc sees it. What the user writes or adopts is theirs and carries no such label. A plain verb ("suggest running X") and a quoted command stay as they are. A doc written earlier with `suggested` or `proposed` means the same.

## Offer protocol

Every skill that writes docs ends with this step, after its own docs are written and checked. It's the only way a skill other than update-jumppoint touches JUMPPOINT (R9.2, N1.4, N6.2).

1. **Ask.** Ask the user one question: "update JUMPPOINT now?" (with `AskUserQuestion` if it's available, recommended answer yes). Never skip the question and never treat silence or an earlier yes as a yes.
2. **On no:** stop. Don't read, write or touch `docs/JUMPPOINT.md`; it stays unchanged. Say `/update-jumppoint` refreshes it anytime.
3. **On yes:** start one subagent (the Agent tool), on the model § Agent models gives `update-jumppoint`, with this one-line brief, and do nothing else with JUMPPOINT yourself:

   > Run the update-jumppoint skill on this project's docs/ as the offer protocol's relay: reply first with only your AI-generated suggested next steps, then wait for my answer. Write JUMPPOINT with my answer and reply with exactly one line: the file's line count, the next step it names and the new-window command, or the error.

4. **Relay, in two steps** (D48, D67). The subagent first replies with only its suggestions: an `AI-generated suggested next steps:` line, then 3–4 numbered steps, each with its exact command, the recommended one first. Ask the user one question, saying the options are AI-generated suggestions, with those steps as the options and free text allowed. Send the answer back to the same subagent (SendMessage). It writes JUMPPOINT with the user's pick or own text as the main step and the rest of its suggestions as alternatives (at most three), then replies with its one line. Show the user that line as is. Don't read JUMPPOINT afterwards to check it; the subagent did.

**tweak's exception** (R23.4): tweak makes no offer, and amend makes no offer either when tweak runs it.

**wireframe's exception** (R17.2): wireframe makes no offer, so a run leaves exactly one HISTORY entry in `docs/`. A skill it hands over to (grill-requirements, to-flows) still makes its own.

**implement-phase's exception** (D30): at the end of a phase, implement-phase doesn't ask step 1's question. It always runs update-jumppoint with the relay above and commits JUMPPOINT on the phase branch through its script, never on the default branch, so one merge carries the code, the archive and the next step (§ Dev flow).

## Agent models

Every agent the pack starts, its role and its default model (D58). Skills point here and name no model themselves (D19).

| Agent | Started by | Role | Default model |
|---|---|---|---|
| update-jumppoint | § Offer protocol; implement-phase, end of a phase | writer | `sonnet` |
| implementer | implement-phase, one per claimed task | writer | `sonnet` |
| tweak's writer | tweak | writer | `sonnet` |
| review fixes | implement-phase, after review-phase | writer | `sonnet` |
| merger | implement-phase, merge conflicts | writer | `sonnet` |
| to-flows | grill-requirements | writer | `sonnet` |
| Spec reviewer | review-phase | reviewer | `opus` |
| Standards reviewer | review-phase | reviewer | `opus` |

**Passing the model:** before starting an agent, run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/implement-phase/scripts/agent_models.py"` from the project root, and pass the model it prints for the agent's role (`writers:` or `reviewers:`) as the Agent tool's `model`. Show the user each `ignored` line it prints. One run serves every agent a skill starts.

**Override:** a project changes both roles with one decision line in REQUIREMENTS, `Agent models: writers <model>, reviewers <model>` (D66). Only decision lines count, never prose that mentions it, and the last well-formed one wins; a malformed one is ignored (D49). With none, the table's defaults apply.

## Free-text answers

When the user answers a skill's question by typing `/huh`, `/wait-what` or `?` in the free-text box, that is not an answer (D26). Don't guess one. Re-pitch that question in plain words, using GLOSSARY terms: what prompted it, and each option's consequence. Then ask it again, the same way as before. Repeat as often as the user asks.

## Dev flow

The pack's default git and CI flow (D39). implement-phase follows it; its steps go through implement-phase's script (`skills/implement-phase/scripts/phase_git.py`), named by command below.

1. **Phase branch.** The first `claim` of a phase makes its integration branch `phase/NN-slug` from the default branch (main). Parallel phases each branch from main and merge in any order (D43). When a blocking phase is built but not on main, the first `claim` asks each time: wait, or stack (`claim --stack`, the phase branch starts from the blocker's branch) (D42, D43).
2. **Task branches in worktrees.** Each `claim` commits the claim on the phase branch, then opens the task branch `phase/NN-slug-tNN` in the worktree `.worktrees/NN-slug-tNN`; `status` reads the graph at the phase branch's tip (D10).
3. **Land.** `land` merges a finished task branch into the phase branch, sets its tag and removes its worktree; `cleanup` removes the run's leftover worktrees (D10).
4. **Review, fix, archive.** When every task is `✅`: review-phase reviews the phase branch, `fix` opens the review-fixes worktree, `land --fixes` merges it back, and `archive` writes the HISTORY entry and deletes the phase folder in one commit (D17).
5. **JUMPPOINT on the phase branch.** `jumppoint` opens a worktree at the phase branch's tip, where update-jumppoint writes JUMPPOINT; `land --jumppoint` commits it on the phase branch, never on the default branch (D30, D40).
6. **Attribution, then the merge mode.** `handover` reads the project's merge mode and acts on it; in the two push modes, the attribution check script (`skills/implement-phase/scripts/check_attribution.py`) runs on the phase branch first, before the push: flagged unpushed commits are cleaned and pushed ones only listed, which doesn't stop the push; a failed check stops it with nothing pushed. In `by hand` it prints the check's command for the user to run before pushing (D24, D45, D46, D49). No git hook (D45).
7. **The user merges and opens a new window.** The phase branch reaches main by the merge mode (the user merges by hand, or the PR is merged); then the user opens a new window for the next step (D40).

**New-window warning:** a new window sees the next step only after the phase PR, with its JUMPPOINT, is merged into main. Open it once the merge is done, not before. To look before the merge, give gather-jumppoint the phase branch: `/budhilthijm-skills:gather-jumppoint phase/NN-slug` reads that branch's JUMPPOINT and leaves the checkout alone (D61).

**Merge mode.** How a finished phase reaches main is one D-id per project, asked by grill-requirements and changed with amend (D24). Its line reads `Merge mode: ` then exactly one of `by hand` (stop; the user pushes and merges), `push + PR` (push the phase branch and open a PR) or `push + watch CI + merge` (push, open a PR, watch CI and merge only on green; red or pending CI stops with the failure shown and no fix attempted, D41). The last match wins (D49). With no merge-mode decision, act as `by hand`.

**Override rule.** A project's `docs/flows/dev-<slug>.md` replaces the default steps it covers; the steps it doesn't cover still apply (D39). Skills read any `docs/flows/dev-*.md` before following this section.

## Stale flags

When an ID changes under work already started, the work isn't rewritten; it's flagged. amend writes the flag, through its script, into each started phase doc and each started or claimed task file that references the changed ID.

- **Shape:** one line, after the title (in a phase doc, after its meta line), with a blank line before it:

  ```markdown
  **Stale:** <IDs> changed, see HISTORY entry "<YYYY-MM-DD>: <what happened> (<IDs>)". Reconcile this doc with it, then delete this line.
  ```

- **One line per HISTORY entry.** A second amend adds a second line; the same entry never adds two.
- **Cleared by** the user, or the next implement-phase run, after reconciling the doc with the entry: delete the line. update-status never touches it.
- A flagged doc's other text, and its phase's PLAN row and section, stay as they were.
