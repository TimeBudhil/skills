# skills

A Claude Code plugin of skills that turn a developer's requirements and decisions into one standard `docs/` set (REQUIREMENTS, PLAN, phases, tasks) and then build from it. Every skill writes from the same shared templates in `templates/`, so each doc has exactly one format.

**Recommended with:** grill-me, an external and optional companion for stress-testing a plan or decision before you record it. The pack does not depend on it and does not ship it.

## Install

```text
/plugin marketplace add TimeBudhil/skills
/plugin install skills@skills
```

Skills are namespaced under the plugin, for example `/budhilthijm-skills:grill-requirements`.

## Main flow

```mermaid
flowchart LR
  grill-requirements --> to-plan --> to-phase-doc --> to-tasks
  to-tasks -- new window --> gather-jumppoint --> implement-phase
  implement-phase -. per task .-> tdd
  implement-phase -. at the end .-> review-phase
```

Start with grill-requirements in any folder, even an empty one. After it, plan the phases, write one phase doc, break it into tasks, then open a fresh window, gather context from JUMPPOINT and build the phase. update-status and update-jumppoint keep the docs current along the way; amend and restructure handle changes and existing projects.

### When to open a new window

implement-phase commits the next step to JUMPPOINT on the phase branch. A new window sees the next step only after the phase PR, with its JUMPPOINT, is merged into main. Merge first, then open the window. To look before the merge, run `/budhilthijm-skills:gather-jumppoint phase/NN-slug` in the new window: it reads that branch without checking it out. The full git and CI flow is in `templates/CONVENTIONS.md` § Dev flow.

## Skills

Status: `✅` built in this version, `⬜` planned.

| Skill | Purpose | Reads | Writes | Status |
|---|---|---|---|---|
| `grill-requirements` | Interview the user until the project's scope is pinned down; update mode keeps existing IDs | JUMPPOINT, REQUIREMENTS, GLOSSARY and code when they exist; greps HISTORY | REQUIREMENTS, GLOSSARY, HISTORY, `flows/INDEX.md` (and flows, through to-flows) | `✅` |
| `to-plan` | Group R-ids into ordered phases with dependencies; a re-run keeps started phases | REQUIREMENTS (by ID), PLAN | PLAN, HISTORY | `✅` |
| `to-phase-doc` | Write one phase's `phase.md` from its PLAN section, R rows and decisions; asks for missing decisions | PLAN section, the phase's R rows and D-ids (grep), GLOSSARY, VISUAL-IDENTITY (when present, UI phases), flow files (grep by R-id), code | `phase.md`, new D-ids in REQUIREMENTS, HISTORY | `✅` |
| `to-tasks` | Break one phase into vertical-slice task files after the user approves the breakdown | `phase.md`, GLOSSARY | `tasks/NN-slug.md` | `✅` |
| `implement-phase` | Build a phase's frontier tasks (or a subset), claiming each, calling tdd per task and review-phase at the end, then archive the phase | JUMPPOINT, `phase.md`, task files | Code, task checklists; HISTORY on archive; the JUMPPOINT commit on the phase branch; push and PR per the merge mode | `✅` |
| `tweak` | Make one quick code change (a fix, a changed behaviour or an addition, new capabilities included) with no plan or tasks, on its own branch `tweak/<slug>` in `.worktrees/`: one agent writes, tests and commits it there, and you get an Asked / Changed / Extra / Requirements summary with the diff and test result. You then accept it (your branch is fast-forwarded to it, after new commits of yours are merged into the tweak and tested; a reworded or added requirement is recorded through `amend` and comes with it), adjust it, keep the branch for later or reject it. Your checkout changes only on accept, which refuses rather than touch uncommitted work | REQUIREMENTS capability rows (by grep), the code | A `tweak/<slug>` branch and worktree; on accept, a fast-forward to the code and, only when a requirement changes, REQUIREMENTS, HISTORY and GLOSSARY, and for a reworded one the PLAN, phase and task docs `amend` updates or flags. Never pushes | `✅` |
| `update-status` | Set task, requirement and phase status tags; a claim records the branch | Task Status lines, REQUIREMENTS tags, PLAN | Task Status lines, REQUIREMENTS tags, PLAN status, `phase.md` meta line | `✅` |
| `update-jumppoint` | Rewrite JUMPPOINT: rules, doc index, next phase, blocking open questions, next steps with their commands (your main one and 2–3 AI-generated suggestions), then print the gather-jumppoint command for a new window; run at the end of implement-phase and offered by writing skills except tweak, wireframe and to-flows in brief mode (`templates/CONVENTIONS.md` § Offer protocol) | CONVENTIONS, PLAN, REQUIREMENTS (by ID), `phase.md` meta lines | JUMPPOINT | `✅` |
| `gather-jumppoint` | Load just enough context for the next task in a fresh window and show the next steps with their commands, from a named branch if given; read-only | JUMPPOINT, then only the files and IDs it links | Nothing | `✅` |
| `amend` | Change a requirement or decision in place, keep its ID, and update or flag affected phases and tasks; queue an idea in Stretch, add a child requirement or a new capability | REQUIREMENTS (by ID), PLAN, phase docs, task files | REQUIREMENTS, HISTORY, unstarted phase and task docs | `✅` |
| `to-flows` | Write or update one flow file from a description, wireframe or prototype, with its INDEX line; runs alone or in a subagent from a brief | `flows/INDEX.md`, the flow being updated, GLOSSARY, REQUIREMENTS (by ID) | A `flows/<kind>-<slug>.md` file and its `flows/INDEX.md` line | `✅` |
| `restructure` | Map a project's existing docs into the standard set, then offer grill-requirements | The project's existing docs | The doc set, HISTORY, one line in CLAUDE.md | `✅` |
| `merge-docs` | Merge two doc sets into one at the repo root `docs/`: check and ask first, restructure a source not in the layout, renumber one set's IDs and phases, ask about each clashing GLOSSARY term | Each source's JUMPPOINT, PLAN Phases table and task Status lines; GLOSSARY clashes (grep) | The root doc set (sources deleted), one HISTORY map entry | `✅` |
| `tdd` | Build one task test-first (red, green, refactor) | The task file, GLOSSARY, code | Tests and code | `✅` |
| `review-phase` | Review a phase's branch against its phase doc, tasks, R rows and code standards | The branch diff, `phase.md`, task files, R rows | A findings report (no docs) | `✅` |
| `prototype` | Answer one logic or UI question with throwaway code in a gitignored `prototypes/` folder; the logic branch is the proof-of-concept flow | GLOSSARY, REQUIREMENTS (by ID), code | Prototype code (ignored), `.gitignore`; a D-id in REQUIREMENTS and one HISTORY entry; `VISUAL-IDENTITY.md` (on a yes) | `✅` |
| `wireframe` | Optional: sketch the flows the user lists as greyscale, unstyled screens and links, in Figma when a Figma MCP tool is available, else as HTML in a gitignored `prototypes/<slug>/` folder; offers to-flows and grill-requirements | GLOSSARY, `flows/INDEX.md`, REQUIREMENTS (by ID) | Wireframe (Figma, or ignored HTML), `.gitignore`; one HISTORY entry | `✅` |
| `huh` | Re-pitch the last message in plain words, with its context and GLOSSARY terms | The last message, GLOSSARY | Nothing | `✅` |
| `get-takeaways` | List this conversation's potential features, decisions and action items as three plain lists in chat | The conversation only | Nothing | `✅` |

## Docs

Every doc lives in the project's `docs/`. Its template, with the full rules, is in `templates/`; the ID scheme, status tags, layout and archive rule are in `templates/CONVENTIONS.md`.

| Doc | What it holds | Written by | Read by |
|---|---|---|---|
| `JUMPPOINT.md` | The read-first file: read and update rules, doc index, next phase, blocking open questions | update-jumppoint | Every session first, whole; gather-jumppoint |
| `REQUIREMENTS.md` | In-Scope, Stretch, Out-of-Scope and Non-functional requirements, Decisions (D) and Open Questions (O) | grill-requirements, to-phase-doc, amend; update-status sets tags | Later skills, by grepping IDs |
| `PLAN.md` | Ordered phases, their R-ids, blockers and status | to-plan; update-status sets status | Only the current phase's section and the Phases table |
| `HISTORY.md` | Append-only log: the why behind decisions, old texts, archived phases | Any skill that adds a decision, retires an ID or archives a phase | Grepped by ID, never read whole |
| `GLOSSARY.md` | One line per domain term | grill-requirements, then any skill that introduces a term | Every skill that writes prose, whole |
| `phase.md` | One phase's problem, solution, behaviours and decisions (`phases/NN-slug/phase.md`) | to-phase-doc | to-tasks, implement-phase, whole |
| `tasks/NN-slug.md` | One vertical slice: what to build, blockers, covered IDs, status, checklist | to-tasks; update-status edits Status | implement-phase and its implementers |
| `VISUAL-IDENTITY.md` | Optional: principles, tokens (colour, type, spacing), layout and how the look was picked, at most 60 lines | prototype, after a yes to its offer | to-phase-doc, for phases that touch UI |
| `flows/<kind>-<slug>.md` | One flow: its F-id, kind, trigger, numbered F-steps naming R or D ids, end state | to-flows | to-phase-doc, the steps that name its R-ids; implement-phase, for `dev-*.md` overrides |
| `flows/INDEX.md` | One line per flow, or `_None._`; always written | grill-requirements, restructure, merge-docs, to-flows | JUMPPOINT's doc index links it; to-flows, grill-requirements (in an update), wireframe |

## Attribution check

Flags commits on a branch whose author or committer is Claude/Anthropic, or whose message has a `Co-Authored-By: Claude` trailer or a "Generated with Claude Code" line. Unpushed flagged commits are rewritten: those lines are dropped and author and committer are reset to your `git config user.name` and `user.email`, with every file left as it was. Commits already on a remote are only listed, never rewritten. Run it from the project, with `<pack>` being this plugin's folder:

```sh
python3 <pack>/skills/implement-phase/scripts/check_attribution.py [--branch NAME] [--base REV]
```

It checks the current branch by default (`--base main` limits it to commits since `main`). Exit code 0 means no flagged commit is left, 2 means flagged commits remain on the remote (listed), 1 is an error.

## NOTICE

Parts of this pack are adapted from Matt Pocock's skills plugin (mattpocock-skills), used under the MIT License, Copyright (c) 2026 Matt Pocock. The plugin layout follows his; to-phase-doc, to-tasks, implement-phase, tdd, review-phase, prototype and huh are adapted from his to-spec, to-tickets, implement-spec, tdd, code-review, prototype and wait-what skills, and each adapted skill names its source at the top. His copyright and permission notice are kept in `LICENSE`.

## License

MIT. See `LICENSE`.
