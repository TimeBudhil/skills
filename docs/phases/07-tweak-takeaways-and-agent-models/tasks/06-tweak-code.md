# 06: tweak: the code change

**What to build:** A new skill makes one quick code change on its own branch `tweak/<slug>`, in a worktree, with no grill, plan or tasks (D56). The main window warns about size, letting the user choose, only when the request is clearly too big (D55); a change needing a new capability is taken. It asks before coding only when needed (D70), a needed file with uncommitted changes included (D68). One agent, on the writer model from the agent models table, writes the code and any test, runs the project's tests and commits in the worktree (D63). The main window checks the branch's diff against the request and the requirement rows, shows it and the test result under the Asked, Changed, Extra and Requirements block (D74), and asks every time: accept, adjust, keep the branch or reject. `tweak_git.py` holds the safety rules of starting, merging and removing. Requirement updates come in a later task.

**Blocked by:** 03

**Covers:** R23.1, R23.2, R23.3, R23.5

**Status:** `✅` verified (branch `phase/07-tweak-takeaways-and-agent-models`)

- [x] The criteria of R23.1 and R23.5 hold in headless runs: the code changes through one agent started on Sonnet, no phase or task file appears, the reply opens with the block and the final question is asked.
- [x] R23.3's criterion holds in those runs: the checkout is as before at the final say, the change is committed on the tweak's branch, and the test result and diff are shown.
- [ ] R23.2's criterion holds: an addition needing a new capability is built and recorded through amend, and a clearly too-big request changes no file before the user chooses.
- [x] With another file already changed, the tweak goes ahead and accepting leaves it as it was; when the change needs that file, it asks first.
- [x] `tweak_git.py`'s safety rules each have a test on a real repository: accept's and reject's refusals, slug in use, detached HEAD, no commits, no repository, a subfolder, another worktree and submodules.
- [x] The instructions say to show failing tests and not recommend accepting, to ask when the agent finds the change too big, and to say so when the project has no tests.
- [x] The README row exists, and all the pack's unit and static tests pass.
