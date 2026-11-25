# 06: Offer update-jumppoint after writing skills

**What to build:** The offer protocol lives once in the conventions file: as its last step a writing skill asks 'update JUMPPOINT now?'. On yes, it runs update-jumppoint in a subagent that returns one line. grill-requirements and to-plan follow it; later skills pick it up as they're built.

**Blocked by:** 01, 05

**Covers:** R9.2, N1.4, N6.2

**Status:** `⬜` ready

- [ ] grill-requirements and to-plan both ask before updating JUMPPOINT
- [ ] On yes, the main transcript holds only the subagent's one-line result
- [ ] On no, JUMPPOINT is unchanged
