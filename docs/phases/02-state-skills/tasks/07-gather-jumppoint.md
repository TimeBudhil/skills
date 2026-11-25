# 07: gather-jumppoint and the fresh-window test

**What to build:** gather-jumppoint reads JUMPPOINT, then only the linked phase doc, its task status lines and the R rows they name (by grep), and gives a short brief: phase, frontier tasks, blocked tasks, open questions, the suggested next command. It writes nothing.

**Blocked by:** 05

**Covers:** R10.1

**Status:** `⬜` ready

- [ ] In a fresh window on a copy of this repo, the brief names the next phase, its open tasks and their R-ids
- [ ] The transcript shows only JUMPPOINT and the files it links being read
- [ ] No file changes after a run
