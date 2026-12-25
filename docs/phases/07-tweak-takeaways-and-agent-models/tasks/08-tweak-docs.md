# 08: tweak: the docs

**What to build:** Once the user accepts, and before the merge, tweak updates the docs on its own branch only if a requirement changed (D57), so code and docs arrive together. A reworded requirement and a new behaviour, a new capability included, both go through amend, which makes no JUMPPOINT offer when tweak runs it and doesn't ask for the wording again. tweak then has update-status tag that row without a task: `✅` if its acceptance check ran and passed, else `🔵`, and the capability rolls up. PLAN isn't edited: the coverage check counts a built row under the phase that already holds its capability (D64), and a capability whose live rows are all built needs no phase (D73). CONVENTIONS names tweak's exception to the offer protocol.

**Blocked by:** 01, 06

**Covers:** R23.4

**Status:** `✅` verified (branch `phase/07-tweak-takeaways-and-agent-models`)

- [x] R23.4's criterion holds in headless runs: a rejected fix leaves docs as they were; an accepted behaviour change merges its row and one HISTORY entry with its code.
- [ ] The changed row is `✅` when its acceptance check ran and passed, and `🔵` when it couldn't run; its capability's tag is rolled up.
- [x] Tagging a row that is retired or doesn't exist is refused with nothing written.
- [x] The coverage check accepts a built row whose capability, or its children, a phase already lists, and still reports an unstarted row in no phase.
- [x] The instructions say that with no REQUIREMENTS no docs are written, and no run offers update-jumppoint.
- [x] All the pack's unit and static tests pass.
