# 06: tweak: the code change

**What to build:** A new skill makes one minor code change on the current branch, with no grill, plan or tasks. The main window agrees the change with the user and checks its size: a request that needs a new capability stops there and points to the full flow (D55). One agent, on the writer model from the agent models table, writes the code and any test and runs the project's tests (D63). The main window shows only the tweak's own diff and the test result, and never commits (D56). It asks first when the tweak must edit a file that already has uncommitted changes (D68), and asks what to do when tests still fail (D69). Requirement updates come in a later task.

**Blocked by:** 03

**Covers:** R23.1, R23.2, R23.3, R23.5

**Status:** `✅` verified (branch `phase/07-tweak-takeaways-and-agent-models`)

- [x] The criteria of R23.1 and R23.5 hold in one headless run: the code changes through one agent started on Sonnet, and no phase or task file appears.
- [x] R23.3's criterion holds in that run: HEAD is unchanged, a test covers the changed behaviour, and the test result and diff are shown.
- [x] R23.2's criterion holds: a request needing a new capability changes no file and points to grill-requirements.
- [x] With another file already changed, the tweak goes ahead and leaves it out of the diff shown; when the tweak needs that same file, it asks first.
- [x] The instructions say to ask the user when tests still fail or the agent finds the change too big, and to say so when the project has no tests.
- [x] The README row exists, and all the pack's unit and static tests pass.

_Superseded:_ the text above on R23.1, R23.2, R23.5 and D55 (the go-ahead and the new-capability stop) is replaced by HISTORY entry "2026-12-24: Amended R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64".

_Superseded:_ how the main window announces and checks a change (R23.5) is replaced by HISTORY entry "2026-12-24: Amended R23.5, D70 (R23.5, D70)".
