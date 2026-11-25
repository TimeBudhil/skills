# 01: to-phase-doc tracer

**What to build:** to-phase-doc, adapted from Pocock's to-spec, takes a phase number and writes `phase.md` in that phase's folder from the phase-doc template. It synthesizes from the phase's PLAN section, its R rows and D-ids found by grep, GLOSSARY and the codebase, and checks the proposed test seams with the user first.

**Blocked by:** None (can start immediately)

**Covers:** R5.1, R5.2, N1.3

**Status:** `✅` verified (branch `p03-t01-02`)

- [x] Run on phase 04 of a copy of this repo, the output has every template heading and names R7, R13, R14 and the right N and D-ids
- [x] The transcript shows only grep or section reads of REQUIREMENTS
- [x] The output is compared with the hand-written 04 phase doc, and structural differences are fixed in the template or the skill

_Checked by:_ `python3 tests/check-phase-doc.py <fixture> 04 --transcript <run.jsonl> --compare <hand-written phase.md>` on a headless run. The comparison found one structural gap: the hand-written doc has an "Acceptance for the phase" check (PLAN's "Done when") the template lacked, so it was added to the PHASE template and the skill. The hand-written doc's "Same seam" label differs from the template's "Seam"; the template wins.
