---
name: tdd
description: Build one task test-first (red, green, refactor) at the seam its phase doc names, testing behaviour through public interfaces, not internals. Use when implement-phase or an implementer builds a task, or when the user wants a feature or bug fix built test-first, mentions "red-green-refactor", or wants integration tests.
---

# TDD

_Adapted from Matt Pocock's `tdd` skill (MIT; see README § NOTICE and LICENSE). Kept: what a good test is, the anti-patterns, vertical slices, red before green, [tests.md](tests.md) and [mocking.md](mocking.md) as they are. Replaced: seams confirmed with the user (the phase doc names them) and the outside design and review skills. Added: one task per invocation, a refactor step after green, the commit._

Build **one task** red → green → refactor. The tests go through the seam the task's phase doc names and check behaviour, so they survive refactors.

## The docs you read

- **The task:** `docs/phases/NN-slug/tasks/NN-slug.md`, whole: What to build and the checklist are the behaviour to deliver. The caller (implement-phase, or the user) names it; if no one does, ask which task.
- **The seam:** the `**Seam:**` bullet under Testing Decisions in that phase's `phase.md` (grep `Seam:`). The phase doc is where the seams were agreed, so don't re-ask. Read its Fixtures and Checks bullets too.
- **Vocabulary:** `docs/GLOSSARY.md`, if it exists, so test names and interface names use the project's terms. Respect the D-ids in REQUIREMENTS that touch the area (grep the D-id for its why in HISTORY).
- **Run without the docs:** called outside the pack's docs (a plain feature or bug fix), write down the seams you'll test, each with a one-line note on what it catches and what it misses, and confirm them with the user before writing any test.

If the phase doc names no seam, or the task needs one it doesn't name, stop and ask the user. No test is written at an unagreed seam.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## What a good test is

Tests verify behaviour through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification: "user can checkout with valid cart" tells you exactly what capability exists, and it survives refactors because it doesn't care about internal structure.

A **seam** is the public boundary you test at: the interface where you observe behaviour without reaching inside (a CLI and its output, an HTTP endpoint, a module's exported functions, the docs a skill leaves). Tests live at seams, never against internals.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for when to mock.

## Anti-patterns

- **Implementation-coupled:** mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behaviour hasn't changed.
- **Tautological:** the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction. Expected values come from an independent source: a known-good literal, a worked example, the task or the spec.
- **Horizontal slicing:** writing all tests first, then all implementation. Bulk tests verify _imagined_ behaviour and commit you to a test structure before you understand the code. Work in **vertical slices**: one test → one implementation → repeat, each test a **tracer bullet** that responds to what the last cycle taught you.

## Process

1. **Plan the slices.** List the behaviours the task's What to build and checklist ask for, in the order you'll build them, each tied to the seam it's tested at. Done when every checklist item maps to a slice or is marked as a check that isn't a test (for example, a portability run).
2. **Red.** Write one test for the next slice, through the seam. Run it and see it fail for the expected reason (the behaviour is missing, not a typo or import error). Done when it fails that way.
3. **Green.** Write only enough code to pass it. Don't anticipate later tests or add speculative features. Run the whole suite. Done when everything passes.
4. **Repeat** 2–3 for each slice. Done when every slice from step 1 has a passing test.
5. **Refactor.** With the suite green, remove duplication and tidy names and structure inside the code you touched, without changing behaviour or the seam. Run the suite after each change. Done when it's still green and nothing in the task is left half-built. A test you had to change here was coupled to internals: rewrite it to go through the seam.
6. **Commit** on the current branch, never the project's default branch: the tests and the code together, so the commit's tests fail on its parent and pass on it. Done when the commit exists.
7. **Report** to the caller: the commit, the tests added, which checklist items ran and passed, and any item whose check couldn't run here and why. Don't tick the checklist or move the status yourself unless the caller asked: implement-phase and the implementer own those, through update-status. Done when the caller has all four.

## Rules of the loop

- **Red before green.** No production code without a failing test that asks for it.
- **One slice at a time.** One seam, one test, one minimal implementation per cycle.
- **One task per invocation.** A second task is a second run.
- **Ask, don't guess.** A behaviour the task leaves open that needs a decision with no D-id goes back to the user.
