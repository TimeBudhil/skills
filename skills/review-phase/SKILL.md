---
name: review-phase
description: "Review a phase's integration branch since it split off, on two axes: Spec (does the code do what the phase doc, its tasks and their R rows ask, acceptance criteria included?) and Standards (does it follow the project's documented conventions?). Runs both reviews in parallel sub-agents and reports them side by side; every finding names a file and the R-id or task it breaks. Use when implement-phase finishes a phase's tasks, or when the user wants to review a phase, its branch, or run review-phase on a phase number."
---

# Review Phase

_Adapted from Matt Pocock's `code-review` skill (MIT; see README § NOTICE and LICENSE). Kept: the fixed point and three-dot diff, the two separate axes in parallel sub-agents, the smell baseline, side-by-side aggregation without reranking. Replaced: the issue tracker; the spec is the phase folder and its R rows. Added: every finding cites a file and an R-id or task._

Two-axis review of a phase's **integration branch** against the point where it split off:

- **Spec**: does the code do what the phase doc, its tasks and the R rows they cover ask, acceptance criteria included?
- **Standards**: does the code follow the project's documented conventions?

Both axes run as **parallel sub-agents** so they don't pollute each other's context; then this skill puts their findings side by side.

## The docs you read

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns paths, IDs and status tags; `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md` and `PHASE.md` own the task and phase doc shapes.
- **Spec:** `docs/phases/NN-slug/phase.md`, every task file in its `tasks/` folder, and each R and N row they name, found by grepping `docs/REQUIREMENTS.md` for the ID (never read REQUIREMENTS whole). A bare capability such as `R3` stands for all its children.
- **Input:** the phase number (or `NN-slug`), and optionally the branch to review. If the user names no phase, ask which.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

This skill reads and reports. It writes no file, edits no status and commits nothing; fixes are the caller's job.

## Process

### 1. Pin the branch and fixed point

- **Branch:** the one the user or caller names; otherwise the current branch. If that is the default branch, look for a branch named after the phase slug (`git branch --list '*NN-slug*'`) and ask if there isn't exactly one.
- **Fixed point:** where the branch split off: `git merge-base <default-branch> <branch>`. The default branch is `main` or `master`, or whatever `git symbolic-ref refs/remotes/origin/HEAD` names. A fixed point the user names wins.
- Capture the diff command once: `git diff <fixed-point>...<branch>` (three-dot), and the commit list: `git log <fixed-point>..<branch> --oneline`.
- Confirm the refs resolve (`git rev-parse`) and the diff is non-empty. A bad ref or empty diff fails here, not inside two sub-agents.

Done when the branch and fixed point resolve, and the diff command gives a non-empty diff.

### 2. Gather the spec

1. Find `docs/phases/NN-slug/` and read `phase.md` and every task file in `tasks/` whole, as they are on the branch.
2. Collect the R and N ids from the phase meta line (`closes`, `checks`) and each task's `**Covers:**` line. Grep REQUIREMENTS for each and keep the rows: their Behaviour and Acceptance columns are the spec.
3. Keep each task's checklist: every item is an acceptance check the code must meet.

If the phase folder is missing (already archived, or never written), say so and skip the Spec sub-agent.

Done when you have every R and N row the phase names and every task's checklist, or you've noted the phase folder is missing.

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written: `CONTRIBUTING.md`, `CODING_STANDARDS.md`, `CLAUDE.md`, `AGENTS.md`, style guides under `docs/`, and the formats and conventions the project's docs follow. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

Done when you have the list of standards files (with `CODING_STANDARDS.md` or `CONTRIBUTING.md` on it if either exists).

### 4. Spawn both sub-agents in parallel

Issue both sub-agent calls together, in the foreground, on the models `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Agent models gives `Spec reviewer` and `Standards reviewer`, and collect the reports they return. Each finding in both briefs uses one line, and only findings are listed (nothing for items that are met):

`- <file>[:line] · <R-id or task NN or the standard broken> · <finding> (hard | judgement)`

**Standards sub-agent prompt** includes:

- The diff command and commit list.
- The standards-source files from step 3, **plus the smell baseline from step 3** pasted in full (the sub-agent has no other access to it).
- The brief: "Report, per file where relevant, (a) every place the diff breaks a documented standard: cite the standard (its file and the rule); and (b) any baseline smell you spot: name it and quote the hunk. Documented-standard breaches can be hard; baseline smells are always judgement calls, and a documented standard overrides the baseline. Skip anything tooling enforces. Every finding starts with the file it is in. Under 400 words."

**Spec sub-agent prompt** includes:

- The diff command and commit list.
- The paths of the phase doc and task files, and the R and N rows from step 2 pasted in full.
- The brief: "Check every task checklist item and every R row's Acceptance against the diff. Report: (a) acceptance items or R rows that are missing or partial; (b) behaviour in the diff nothing asked for (scope creep); (c) items that look implemented but wrongly. Every finding names the file it is in (for a missing item, the file that should hold it, or the task file whose checklist item is unmet) and the R-id or task number it breaks, and quotes the spec line. Under 400 words."

If the spec is missing, skip the Spec sub-agent and say so in the final report.

Done when both sub-agents (or the Standards one alone, when the spec is missing) have returned their reports.

### 5. Aggregate

Present the two reports under `## Spec` and `## Standards` headings, verbatim or lightly cleaned. Keep each finding on its one line, starting with its file. List only findings: an item that is met, or a smell check that found nothing, is not a list item. Do **not** merge or rerank findings across axes (see _Why two axes_). An axis with no findings says `_No findings._`.

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes.

Done when the report has both headings, one line per finding, and the summary line.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every convention but skips an acceptance item → **Standards pass, Spec fail.**
- Code that meets every acceptance item but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.
