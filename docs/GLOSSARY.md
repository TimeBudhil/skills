# budhil-thijm-skills: Glossary

_Last updated: 2026-11-25_

| Term | Meaning |
|---|---|
| Pack | This plugin: the full set of skills and templates |
| Doc set | The standard files in a project's `docs/`: JUMPPOINT, REQUIREMENTS, PLAN, HISTORY, GLOSSARY, phases/ |
| JUMPPOINT | `docs/JUMPPOINT.md`, the read-first file: rules, doc index, next phase, open questions |
| Capability | A top-level requirement (`R1`) grouping specific requirements |
| Specific requirement | One testable behaviour (`R1.1`) with an acceptance criterion |
| Decision | A one-line `D<n>` in REQUIREMENTS.md; its why is in HISTORY.md |
| Phase | An ordered group of R-ids in PLAN.md, with its own folder `phases/NN-slug/` |
| Task | One vertical slice of a phase, `tasks/NN-slug.md`, with blockers and acceptance checks |
| Frontier | Tasks whose blockers are all ✅ and whose status is ready |
| Claim | A task's "in progress + branch" status, which stops other windows taking it |
| Archive | Writing a finished phase's summary to HISTORY, then deleting its folder |
| Main flow | grill-requirements → to-plan → to-phase-doc → to-tasks → (new window) gather-jumppoint → implement-phase |
