# 02: to-phase-doc missing decisions and guards

**What to build:** When a choice the user stories need isn't settled by a D-id, a requirement or the code, to-phase-doc asks inline with a recommended option, then appends the D-id and its HISTORY entry before writing. It refuses a done phase, warns before rewriting a phase whose tasks exist, and can write several phases in one run.

**Blocked by:** 01

**Covers:** R5.3

**Status:** `✅` verified (branch `p03-t01-02`)

- [x] With one D-id removed from the fixture, a run asks for it, then writes the D-id and a HISTORY entry
- [x] No written phase doc names a decision that isn't a D-id
- [x] A done phase is refused; a phase with tasks prompts before rewrite
- [x] Two phase numbers in one run produce two phase docs

_Checked by:_ `python3 tests/check-phase-doc.py <fixture> 04 05 --refused 01 --new-d-after 20 --transcript <run.jsonl>` on one headless run (phase 01 set `✅`, D10 removed, phase 05's doc and tasks kept), plus a second phase 04 run on an untouched fixture. The run asked for the missing D10 and for six choices the hand-written 04 doc had made without D-ids, wrote the D lines and one HISTORY entry before any phase doc, refused 01, asked before rewriting 05, and wrote 04 and 05. "No undeclared decision" is checked mechanically only as "every D-id named is live"; the rest was read in the transcript.
