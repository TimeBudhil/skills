# 06: Offer update-jumppoint after writing skills

**What to build:** The offer protocol lives once in the conventions file: as its last step a writing skill asks 'update JUMPPOINT now?'. On yes, it runs update-jumppoint in a subagent that returns one line. grill-requirements and to-plan follow it; later skills pick it up as they're built.

**Blocked by:** 01, 05

**Covers:** R9.2, N1.4, N6.2

**Status:** `🔵` built, not verified (branch `p02-t06`)
- [ ] grill-requirements and to-plan both ask before updating JUMPPOINT
- [x] On yes, the main transcript holds only the subagent's one-line result
- [x] On no, JUMPPOINT is unchanged

_Checked by `python3 tests/check-offer.py` (static, no, yes) after two headless `/budhil-thijm-skills:to-plan` runs on scratch copies of this repo's docs/ (PLAN removed), answering no and yes: on no JUMPPOINT was byte-identical; on yes the main session started one update-jumppoint subagent, never wrote JUMPPOINT itself, and relayed a one-line result (47-line JUMPPOINT, `check-jumppoint.py` ALL PASS)._
_Unverified, item 1: the static check shows both skills' last step points to § Offer protocol, but grill-requirements wasn't run headless (a full grill needs many answers), and headless runs can't show a real AskUserQuestion prompt, so "asks" was seen only as the to-plan run obeying a pre-supplied answer._
