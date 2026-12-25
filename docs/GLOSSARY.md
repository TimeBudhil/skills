# skills: Glossary

_Last updated: 2026-12-24_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Agent models | Which model each agent a skill starts runs on; defaults in CONVENTIONS, overridable per project | model split |
| AI-generated suggestion | Anything Claude came up with for the user to take or leave; what the user wrote or adopted isn't one | suggestion, proposal |
| Archive | Writing a finished phase's summary to HISTORY, then deleting its folder | |
| Attribution check | The script (run by hand or before a skill pushes) that strips Claude author, committer or trailer marks from unpushed commits | |
| Behaviours | The phase doc section listing edge cases the R rows don't state, each with its R-id | user stories |
| Capability | A top-level requirement (`R1`) grouping specific requirements | |
| Claim | A task's "in progress + branch" status, which stops other windows taking it | |
| Decision | A one-line `D<n>` in REQUIREMENTS.md; its why is in HISTORY.md | |
| Dev flow | How a phase is branched, built, merged and handed on; default in CONVENTIONS § Dev flow, overridable per project | git workflow |
| Doc set | The standard files in a project's `docs/`: JUMPPOINT, REQUIREMENTS, PLAN, HISTORY, GLOSSARY, flows/, phases/ | |
| Flow | One sequence of steps (`F1`) in `docs/flows/<kind>-<slug>.md`, of kind user, dev or other | journey |
| Flow step | One numbered step of a flow (`F1.1`), naming the R or D ids it relies on | |
| Frontier | Tasks whose blockers are all ✅ and whose status is ready | |
| JUMPPOINT | `docs/JUMPPOINT.md`, the read-first file: rules, doc index, next phase, open questions | |
| Main flow | grill-requirements → to-plan → to-phase-doc → to-tasks → (new window) gather-jumppoint → implement-phase | |
| Merge mode | The per-project D-id saying how a finished phase reaches main: by hand, push + PR, or push + watch CI + merge | |
| Pack | This plugin: the full set of skills and templates | |
| Phase | An ordered group of R-ids in PLAN.md, with its own folder `phases/NN-slug/` | |
| Prototype | Throwaway code in `prototypes/<slug>/` that answers one logic or UI question | spike, POC skill |
| Prototypes folder | A gitignored `prototypes/` folder: at the project root for logic prototypes and wireframes, inside the app for UI prototypes | |
| Queued idea | A Stretch item added without investigation, to be grilled later | |
| Re-pitch | Explaining a message or question again, plainly, with its context and GLOSSARY terms (`huh`) | |
| Specific requirement | One testable behaviour (`R1.1`) with an acceptance criterion | |
| Suggested next steps | The main step and 2–3 alternatives (AI-generated suggestions) under Next in JUMPPOINT, each with its command | |
| Takeaways | A conversation's potential features, decisions and action items, listed in chat by get-takeaways | |
| Task | One vertical slice of a phase, `tasks/NN-slug.md`, with blockers and acceptance checks | |
| Tweak | A quick code change (fix, changed behaviour or addition) with no plan or tasks, made on its own branch and merged only if the user accepts it; docs are written with it | |
| Verdict | What a prototype settled: a D-id plus HISTORY line, or one HISTORY line | |
| Visual identity | `docs/VISUAL-IDENTITY.md`, the optional short doc of a front end's principles, tokens and layout | style guide |
| Wireframe | A low-fidelity, unstyled prototype of flows, in Figma or HTML, cheaper in tokens than a prototype | mockup |
