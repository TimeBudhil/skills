# 03: Agent models table and override

**What to build:** CONVENTIONS holds one table of every agent the pack starts, with its role (writer or reviewer) and default model: writers on Sonnet, reviewers on Opus (D58). Every skill that starts an agent passes the model the table gives and points to the table instead of restating it (D19). A project overrides both roles with one decision line, `Agent models: writers <model>, reviewers <model>`, last match wins (D66). It is read from decision lines only, as the merge mode is (D49). A malformed line is named to the user and ignored. The table includes tweak's writer, which a later task starts.

**Blocked by:** None (can start immediately)

**Covers:** R25.1, R25.2, R25.3

**Status:** `🟡` in progress (branch `phase/07-tweak-takeaways-and-agent-models-t03`)

- [x] R25.1's criterion holds: a static check finds every place a skill or CONVENTIONS starts an agent and matches it to a table row.
- [x] Each of those places points to the table and names no model itself.
- [x] R25.2's criterion holds: in one headless implement-phase run on a fixture, implementers start on Sonnet and review-phase's two agents on Opus.
- [x] R25.3's criterion holds: with an override line the named models are used; with none, the table's; with two, the last.
- [x] A malformed override line is reported and the defaults are used; prose that mentions agent models isn't read as an override.
- [x] All the pack's unit and static tests pass.
