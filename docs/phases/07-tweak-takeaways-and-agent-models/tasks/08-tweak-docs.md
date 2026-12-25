# 08: tweak: the docs

**What to build:** After tests pass, or after the user's answer when they don't (D69), tweak updates the docs only if a requirement changed (D57). A reworded requirement and a small new behaviour both go through amend, which makes no JUMPPOINT offer when tweak runs it. tweak then has update-status tag that row without a task: `✅` if its acceptance check ran and passed, else `🔵`, and the capability rolls up. PLAN isn't edited: the coverage check counts a built row under the phase that already holds its capability (D64). CONVENTIONS names tweak's exception to the offer protocol.

**Blocked by:** 01, 06

**Covers:** R23.4

**Status:** `🟡` in progress (branch `phase/07-tweak-takeaways-and-agent-models-t08`)

- [x] R23.4's criterion holds in headless runs: a bug fix leaves no docs change; a behaviour change leaves its row and one HISTORY entry.
- [ ] The changed row is `✅` when its acceptance check ran and passed, and `🔵` when it couldn't run; its capability's tag is rolled up.
- [x] Tagging a row that is retired or doesn't exist is refused with nothing written.
- [x] The coverage check accepts a built row whose capability, or its children, a phase already lists, and still reports an unstarted row in no phase.
- [x] With no REQUIREMENTS, the code change is made and tweak says no docs were updated; no run offers update-jumppoint.
- [x] All the pack's unit and static tests pass.

_Unverified:_ the changed-row tag item: the headless runs showed only `✅` (check ran and passed). No run had a check that couldn't run, so tweak choosing `🔵` is checked by the written rule alone (`update-status --row` writing `🔵` and rolling up passes its unit test); the four-run limit was used.
