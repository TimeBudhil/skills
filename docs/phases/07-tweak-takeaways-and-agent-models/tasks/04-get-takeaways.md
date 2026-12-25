# 04: get-takeaways skill

**What to build:** A new skill lists what the current conversation produced as three plain lists in chat: potential features, decisions and action items, one line per item (D53). It reads no docs, writes no files and makes no JUMPPOINT offer. An item the user already rejected isn't listed as open. The README has its row.

**Blocked by:** None (can start immediately)

**Covers:** R24.1, R24.2

**Status:** `✅` verified (branch `phase/07-tweak-takeaways-and-agent-models`)

- [x] R24.1's criterion holds: after a headless conversation that holds a feature idea, a decision and an action item, the reply has the three lists with each item in the right one.
- [x] In that conversation, an idea the user rejected isn't listed as open.
- [x] With nothing to list, all three lists say none.
- [x] R24.2's criterion holds: the run works in an empty folder, and its transcript shows no project file read or written.
- [x] The README row exists, and all the pack's unit and static tests pass.

_Superseded:_ the text above on R24.1 and D53 is replaced by HISTORY entry "2026-12-24: Amended R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64".
