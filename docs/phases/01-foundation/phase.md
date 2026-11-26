# Phase 01: Foundation

_Written 2026-11-25 · closes R1, R2, R3 · checks N2.1, N2.2, N3.1 · decisions D1–D4, D7, D9, D12, D13, D19 · blocked by: none · status `🔵`_

## Problem Statement

Right now the requirements skill is a single folder in the author's global skills directory. Its output format lives inside that folder, and no other skill shares it. Nothing is installable, nothing is versioned, and no doc format is defined other than REQUIREMENTS.md. Every later skill in the pack (to-plan, to-phase-doc, to-tasks, implement-phase, amend, restructure) has to write the same docs in the same shape, but there is no shared definition of those docs to write from. grill-requirements is the main starting point, and it still writes only REQUIREMENTS.md, to the current directory, with three status tags and no Decisions, Glossary or History.

## Solution

The repo becomes an installable Claude Code plugin with a marketplace manifest. One shared templates folder at the plugin root holds a template for every doc in the standard set. Each skill points to that folder and never copies a template into its own instructions, so a format is changed in exactly one place. grill-requirements moves into the plugin and is upgraded. It writes REQUIREMENTS.md (now with Decisions and Open Questions), GLOSSARY.md and HISTORY.md into the project's `docs/`, all from the shared templates, and it still works in an empty folder with nothing else installed. The README explains the pack, gives MIT credit for the adapted material, and recommends grill-me as an external companion. The old global copy of grill-requirements is removed once the plugin version works.

## User Stories

1. As the author, I want to install the pack with `/plugin marketplace add` on the repo, so that I don't copy skill folders by hand.
2. As the author, I want every pack skill listed after install, so that I can see the pack is complete.
3. As the author, I want pack skills namespaced under the plugin, so that they don't collide with other plugins' skills of the same name.
4. As the author, I want one template file per doc (JUMPPOINT, REQUIREMENTS, PLAN, HISTORY, GLOSSARY, phase doc, task file), so that every doc has exactly one definition.
5. As the author, I want templates in one shared folder that every skill points to, so that changing a format once changes it for every skill (D19).
6. As the author, I want no skill's instructions to contain a doc's headings, so that templates and skills never drift apart.
7. As a skill, I want each template to state its fixed headings, required fields and budget, so that two runs produce the same structure (N2.1).
8. As a skill, I want each template to say which skills write it and which read it, so that ownership is clear without reading every skill.
9. As the author, I want every doc in the project's `docs/` with UPPERCASE names, and phases in `docs/phases/NN-slug/`, so that every project has the same layout (R2.2).
10. As the author, I want the ID scheme (R/N with children, S, X, D, O; phase NN; task NN) written down once, so that IDs mean the same thing in every doc (R2.3).
11. As the author, I want IDs never renumbered or reused, with removed IDs marked retired, so that references in HISTORY and old commits stay valid (N2.2).
12. As the author, I want the status tags ⬜ 🟡 🔵 ✅ defined once and used on requirement rows, tasks and phases, so that progress reads the same everywhere (R2.4).
13. As the author, I want REQUIREMENTS.md to have a Decisions section of one-line D-ids and an Open Questions section of O-ids, so that requirements and decisions live together (D4).
14. As the author, I want each D-id to have a HISTORY entry with its why and the alternatives rejected, so that the reasoning is recoverable without cluttering REQUIREMENTS (R2.5).
15. As the author, I want HISTORY.md to be append-only, newest at the bottom, with a fixed entry shape, so that skills can append without reading it (R2.6).
16. As the author, I want the phase-archive rule (HISTORY summary first, then delete the folder) defined in the templates, so that every skill that archives does it the same way (R2.7).
17. As the author, I want grill-requirements to run in an empty folder with nothing else installed, so that it stays the main starting point (R3.1).
18. As the author, I want grill-requirements to read JUMPPOINT, REQUIREMENTS and code when they exist, so that a re-run updates rather than restarts (R3.2).
19. As the author, I want a re-run to keep existing IDs and change only gaps and the moves I ask for, so that downstream phases and tasks keep pointing at the right rows.
20. As the author, I want grill-requirements to write REQUIREMENTS, GLOSSARY and HISTORY from the shared templates, so that the first run produces the full starting doc set (R3.3).
21. As the author, I want decisions made during the interview recorded as D-ids with their why in HISTORY, so that architecture choices don't get lost in the transcript.
22. As the author, I want domain terms that come up in the interview added to GLOSSARY.md, so that later phase docs and tasks use the same words.
23. As the author, I want the current interview rules kept (four buckets, two-level IDs, acceptance criteria, rounds of clickable questions with a recommended option, pushback on vague answers), so that the upgrade doesn't lose what works (R3.4).
24. As the author, I want grill-requirements to write all docs into `docs/`, not the current directory, so that it matches the layout.
25. As a friend installing the pack, I want a README with the main flow, one row per skill (purpose, reads, writes) and one row per doc, so that I understand the pack without reading every skill (R1.2).
26. As the author, I want the README to recommend grill-me as an optional external companion, so that I remember to use it without the pack depending on it (R1.5, D13).
27. As the author, I want MIT credit for Matt Pocock's adapted material, in the repo and in each adapted skill, so that the license is respected (R1.3).
28. As the author, I want no personal names, paths or emails anywhere in the pack, so that it can be shared as-is (N3.1).
29. As the author, I want the old global grill-requirements removed once the plugin version works, so that only one version can trigger (R1.4).

## Implementation Decisions

- **Plugin layout:** a plugin manifest plus a marketplace manifest at the repo root, like Matt Pocock's plugin; one skill folder per skill; a `templates/` folder at the plugin root.
- **Referencing shared templates:** skills reference templates through `${CLAUDE_PLUGIN_ROOT}/templates/…`. This is the documented, in-use mechanism for plugin skills to reach files outside their own folder (several official plugins use it). Use `${CLAUDE_SKILL_DIR}` only for files that belong to a single skill.
- **A template's contents:** the fixed skeleton of the doc, then a short "Rules" header: who writes the doc, who reads it and how (whole, by section, by grep), its budget, and its update rules. Skills follow these rules and don't restate them.
- **Templates in this phase:** JUMPPOINT, REQUIREMENTS, PLAN, HISTORY, GLOSSARY, phase doc, task file. Templates that later phases consume (PLAN, phase doc, task file) are defined here so later skills only implement behaviour against them.
- **Conventions file:** the ID scheme, status tags, layout and archive rule live in one shared conventions reference next to the templates, and both templates and skills point to it. JUMPPOINT's read and update rules are generated from it (D7).
- **REQUIREMENTS template:** today's template, plus the Decisions (D) and Open Questions (O) sections and the four status tags on every project, not only on existing codebases. The 🔵 tag means built but not verified.
- **HISTORY entry shape:** a dated heading naming the IDs, then what changed, the why, the alternatives rejected, and the old text when something was replaced.
- **grill-requirements migration:** move the skill's process into the plugin. Its NFR checklist and example stay as files owned by that skill (they're inputs to the interview, not doc formats). Its own REQUIREMENTS template is replaced by the shared one.
- **grill-requirements process changes:** the output paths move to `docs/`; it adds GLOSSARY and HISTORY writing; the interview records decisions; the existing "check what exists" step also reads JUMPPOINT when present. When it finishes, it offers update-jumppoint (the offer is wired up once phase 02 ships update-jumppoint).
- **Vendored material:** a NOTICE section in the README and the license file credit Matt Pocock (MIT). Each adapted skill names its source at the top.
- **No size cap** on SKILL.md files (D9). The author reviews every drafted skill.
- This repo's own `docs/` stays as it is. It's the first project that uses the pack, not part of the plugin.

## Testing Decisions

- **Seam:** run the skill, check the docs it leaves. A good test runs a skill on a throwaway fixture project and checks only the resulting `docs/`: headings match the template, IDs are valid and unique, links resolve, budgets hold. It never checks how the skill phrased its questions.
- **Fixtures:** an empty folder (R3.1), and a small existing project with an existing REQUIREMENTS.md for update mode (R3.2).
- **Checks:**
  - The plugin installs from a local marketplace and lists every skill (R1.1).
  - Editing one template heading in a scratch copy changes grill-requirements' output (R2.1).
  - Searching every SKILL.md for a template's headings finds nothing (R2.1).
  - Searching the pack for the author's name and home path finds nothing (N3.1).
  - A re-run of grill-requirements keeps all existing IDs (N2.2).
- **Acceptance for the phase:** the plugin installs, all templates exist, and a grill-requirements run in an empty folder produces the three docs from them (PLAN "done when").
- **Prior art:** none in this repo. The checks are a manual checklist for now; S4 (linter) and S2 (evals) automate them later.

## Out of Scope

- Every skill other than grill-requirements (phases 02–05). Their templates are written here; their behaviour is not.
- Wiring the update-jumppoint offer (phase 02).
- Remote trackers (X1), other agents (X2), bundling grill-me (X3).
- Small-project adjustments (S6) and the queued ideas S7–S11.

## Further Notes

- The phase doc template is defined in this phase but this phase doc is written by hand. Once the template exists, check that this file fits it, and adjust whichever is wrong.
- Phases 02 and 03 can start in parallel as soon as this phase is ✅.
