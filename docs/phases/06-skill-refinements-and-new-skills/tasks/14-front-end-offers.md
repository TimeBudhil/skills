# 14: Front-end offers and to-phase-doc reads

**What to build:** prototype's UI branch offers to write or update VISUAL-IDENTITY after a variant is picked, and prototype offers to-flows when a run settled a flow. No skill requires VISUAL-IDENTITY. to-phase-doc reads VISUAL-IDENTITY for phases that touch UI when it exists, and cites the F-steps that name the phase's R-ids.

**Blocked by:** 02, 03, 13

**Covers:** R16.4, R18.2, R18.3 [to-phase-doc], R21.5 [prototype], R21.6 [to-phase-doc], N1.6

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t14`)

- [ ] R16.4's criterion holds: the offer is asked after a pick, and on yes the doc matches its template
- [ ] N1.6's criterion holds: a written VISUAL-IDENTITY is at most 60 lines
- [x] R18.2's criterion holds: no SKILL.md requires VISUAL-IDENTITY (static check)
- [x] to-phase-doc's SKILL reads VISUAL-IDENTITY conditionally and cites matching F-steps (static check)
- [x] prototype states the to-flows offer (static check)

_Unverified:_ R16.4's fixture half: the one headless run (`tests/run-prototype-ui.sh`) stopped at once on the account's usage limit ("You've hit your 5-hour limit"), so the skill never ran; the static half passes (`tests/test_front_end_offers.py`), and `tests/check-prototype.py --visual-identity` passed on a hand-made fixture. Rerun the script after the limit resets.
_Unverified:_ N1.6: needs the same headless run to write a VISUAL-IDENTITY; the `wc -l` ≤ 60 check is in `tests/check-prototype.py --visual-identity`.
