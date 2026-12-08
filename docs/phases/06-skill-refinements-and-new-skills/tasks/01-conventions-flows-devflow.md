# 01: CONVENTIONS: flows, Dev flow and the huh rule

**What to build:** Extend CONVENTIONS with the F prefix (flow `F1`, step `F1.1`, unique across all flow files) and `docs/flows/` in Layout. Add § Dev flow: the default git and CI flow as F-style steps (phase branch from main, task branches in worktrees, land, review and archive, update-jumppoint on the phase branch, attribution script, merge mode, the user merges and opens a new window), the override rule for a project's `docs/flows/dev-*.md`, and the fixed merge-mode wording (D49). Add the free-text rule for `/huh`, `/wait-what` and `?` answers. Update § Offer protocol with implement-phase's exception (D30) and the two-step relay (D48). Add the new-window warning to README.

**Blocked by:** None (can start immediately)

**Covers:** R2.8, R2.9 [default flow and override rule], R2.10, R20.2 [the rule in CONVENTIONS]

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t01`)

- [ ] CONVENTIONS' ID table has an F row and Layout names `docs/flows/` (R2.8's criterion, static check)
- [ ] § Dev flow names every git step implement-phase's script takes today, plus the JUMPPOINT, attribution and merge-mode steps (static check)
- [ ] § Dev flow states the override rule and the exact `Merge mode: ` wording with its three values
- [ ] README and § Dev flow both carry the new-window warning (R2.10's criterion)
- [ ] CONVENTIONS has the `/huh`, `/wait-what`, `?` free-text rule
- [ ] § Offer protocol states the implement-phase exception and the two-step relay; existing offer checks still pass
