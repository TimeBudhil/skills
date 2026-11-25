# 02: to-plan re-run keeps started phases

**What to build:** A re-run after a requirements change freezes started and done phases (numbers and contents), only re-cuts unstarted ones, gives new phases the next free number, and collapses done phases to one line.

**Blocked by:** 01

**Covers:** R4.3, N1.5

**Status:** `⬜` ready

- [ ] With one phase marked started and a requirement added, a re-run leaves the started phase byte-identical
- [ ] The new requirement lands in an unstarted or new phase
- [ ] Done phases appear as one line each
