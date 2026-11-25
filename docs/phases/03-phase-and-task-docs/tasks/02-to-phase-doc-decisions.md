# 02: to-phase-doc missing decisions and guards

**What to build:** When a choice the user stories need isn't settled by a D-id, a requirement or the code, to-phase-doc asks inline with a recommended option, then appends the D-id and its HISTORY entry before writing. It refuses a done phase, warns before rewriting a phase whose tasks exist, and can write several phases in one run.

**Blocked by:** 01

**Covers:** R5.3

**Status:** `⬜` ready

- [ ] With one D-id removed from the fixture, a run asks for it, then writes the D-id and a HISTORY entry
- [ ] No written phase doc names a decision that isn't a D-id
- [ ] A done phase is refused; a phase with tasks prompts before rewrite
- [ ] Two phase numbers in one run produce two phase docs
