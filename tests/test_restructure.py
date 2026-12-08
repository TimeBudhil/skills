"""restructure (phase 05 task 03, R12.1), tested at the D20 seam: the docs a run
leaves on a throwaway fixture.

- The inventory script lists every source section the mapping has to cover.
- tests/check-restructure.py, the check a real run is judged by, passes on a
  correct result and fails on each way a run can go wrong.

Run: python3 -m unittest tests/test_restructure.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAKE = os.path.join(ROOT, "tests", "make-restructure-fixture.sh")
INVENTORY = os.path.join(ROOT, "skills", "restructure", "scripts", "inventory.py")
CHECK = os.path.join(ROOT, "tests", "check-restructure.py")
SKILL = os.path.join(ROOT, "skills", "restructure", "SKILL.md")
TEMPLATES = os.path.join(ROOT, "templates")
POINTER = os.path.join(ROOT, "skills", "restructure", "scripts", "jumppoint_line.py")
# Known-good: the one line R12.4 and D15 ask for.
LINE = "Read `docs/JUMPPOINT.md` first: it says which docs to read and what to do next."

# Known-good: the fixture's source sections, written out by hand from make-restructure-fixture.sh.
FIXTURE_SECTIONS = [
    "docs/meeting-notes.md § 2026-01-10 sync",
    "docs/meeting-notes.md § Hosting costs",
    "docs/roadmap.md § Milestone 1: basics",
    "docs/roadmap.md § Milestone 2: polish",
    "notes/requirements.md § (intro)",
    "notes/requirements.md § Goals",
    "notes/requirements.md § Features",
    "notes/requirements.md § Not doing",
    "notes/requirements.md § Performance",
]


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def make_fixture(parent, name="proj"):
    path = os.path.join(parent, name)
    r = run("bash", MAKE, path)
    assert r.returncode == 0, r.stderr
    return path


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = make_fixture(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def sections(self, *extra):
        r = run(sys.executable, INVENTORY, self.proj, *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [re.sub(r":\d+ § ", " § ", l) for l in r.stdout.splitlines() if " § " in l]

    def test_lists_every_source_section_and_skips_readme_claude_md_and_code(self):
        self.assertEqual(self.sections(), FIXTURE_SECTIONS)

    def test_each_section_carries_its_line_number(self):
        r = run(sys.executable, INVENTORY, self.proj)
        self.assertIn("docs/roadmap.md:7 § Milestone 2: polish", r.stdout)

    def test_a_file_with_no_level_two_heading_is_one_intro_section(self):
        with open(os.path.join(self.proj, "docs", "ideas.md"), "w") as f:
            f.write("# Ideas\n\nMaybe tags one day.\n")
        self.assertIn("docs/ideas.md § (intro)", self.sections())

    def test_skips_dot_folders_and_dependency_folders(self):
        for d in (".claude", "node_modules/pkg"):
            os.makedirs(os.path.join(self.proj, d))
            with open(os.path.join(self.proj, d, "notes.md"), "w") as f:
                f.write("## Hidden\n\ntext\n")
        self.assertEqual(self.sections(), FIXTURE_SECTIONS)


# A correct restructure of the fixture, written by hand: what a run should leave.
REQUIREMENTS = """# Tasklet: Requirements

_Last updated: 2026-11-25_

## Summary

**Problem:** Keep a personal todo list from the terminal, fast enough to use without thinking.
**Users:** One developer, at the terminal.
**Success looks like:** I stop using sticky notes.
**Constraints:** None stated

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: Todos `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Add a todo with one command | `add "x"` stores x | `🔵` |
| R1.2 | Mark a todo done by its number | `done 1` marks the first | `⬜` |
| R1.3 | List open todos, oldest first | `list` prints oldest first | `⬜` |

## Stretch

_None._

## Out-of-Scope

- **X1: Sync between machines**: one laptop is enough.
- **X2: GUI**: not wanted.

## Non-functional

### N1: Performance `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | Every command is fast | Under 200 ms on 1,000 todos | `⬜` |

## Decisions

_None._

## Open Questions

_None open._
"""

GLOSSARY = """# Tasklet: Glossary

_Last updated: 2026-11-25_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Todo | One item on the list | task |
"""

PLAN = """# Tasklet: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md). No task text here; tasks live in `phases/NN-slug/tasks/`.

_Last updated: 2026-11-25_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Basics | R1 | N1 | none | `⬜` |

**Parallel:** none.

## 01: Basics

- **Closes:** R1 (add, done, list)
- **Why here:** everything else builds on it
- **Done when:** add, done and list work on one JSON file
- **Phase doc:** not written yet

## Not planned

_None._
"""

HISTORY = """# Tasklet: History

Append-only, newest at bottom. Not read by default; grep by ID.

## 2026-11-25: Restructured existing docs into the standard set (R1, N1, X1, X2)

- **Placed:** `notes/requirements.md` § (intro) → REQUIREMENTS.md § Summary
- **Placed:** `notes/requirements.md` § Goals → REQUIREMENTS.md § Summary
- **Placed:** `notes/requirements.md` § Features → REQUIREMENTS.md § In-Scope
- **Placed:** `notes/requirements.md` § Not doing → REQUIREMENTS.md § Out-of-Scope
- **Placed:** `notes/requirements.md` § Performance → REQUIREMENTS.md § Non-functional
- **Placed:** `docs/roadmap.md` § Milestone 1: basics → PLAN.md § 01
- **Archived:** `docs/roadmap.md` § Milestone 2: polish → HISTORY.md, text below
  > Colour output and a `--help` that lists every command.
- **Archived:** `docs/meeting-notes.md` § 2026-01-10 sync → HISTORY.md, text below
  > Talked about whether to use SQLite. Felt heavy for a todo list.
  > Agreed to look again if the list ever passes 10,000 items.
- **Archived:** `docs/meeting-notes.md` § Hosting costs → HISTORY.md, text below
  > None, it runs locally. Wrote this down because someone asked twice.
"""

SOURCES = ["notes/requirements.md", "docs/roadmap.md", "docs/meeting-notes.md"]


NONE_INDEX = "# Demo: Flows\n\n_Last updated: 2026-11-25_\n\n## Flows\n\n_None._\n"


def restructure_by_hand(proj):
    for s in SOURCES:
        os.remove(os.path.join(proj, s))
    os.rmdir(os.path.join(proj, "notes"))
    for name, text in (("REQUIREMENTS.md", REQUIREMENTS), ("GLOSSARY.md", GLOSSARY),
                       ("PLAN.md", PLAN), ("HISTORY.md", HISTORY)):
        with open(os.path.join(proj, "docs", name), "w", encoding="utf-8") as f:
            f.write(text)
    os.makedirs(os.path.join(proj, "docs", "flows"), exist_ok=True)
    with open(os.path.join(proj, "docs", "flows", "INDEX.md"), "w", encoding="utf-8") as f:
        f.write(NONE_INDEX)
    run(sys.executable, POINTER, proj)  # task 04: a correct run adds the CLAUDE.md line


def edit(path, old, new):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    assert old in text, (path, old)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new))


class CheckTest(unittest.TestCase):
    """check-restructure.py <before> <after>: passes on a correct result, fails on each fault."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = make_fixture(self.tmp)
        self.before = os.path.join(self.tmp, "before")
        shutil.copytree(self.proj, self.before)
        restructure_by_hand(self.proj)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def check(self):
        return run(sys.executable, CHECK, self.before, self.proj, "--templates", TEMPLATES)

    def assertFails(self, why):
        r = self.check()
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(why, r.stdout)

    def test_passes_on_a_correct_restructure(self):
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_fails_when_a_source_section_is_not_in_the_mapping(self):
        edit(os.path.join(self.proj, "docs", "HISTORY.md"),
             "- **Placed:** `notes/requirements.md` § Goals → REQUIREMENTS.md § Summary\n", "")
        self.assertFails("notes/requirements.md § Goals")

    def test_fails_when_a_section_is_mapped_twice(self):
        edit(os.path.join(self.proj, "docs", "HISTORY.md"),
             "- **Placed:** `notes/requirements.md` § Goals → REQUIREMENTS.md § Summary\n",
             "- **Placed:** `notes/requirements.md` § Goals → REQUIREMENTS.md § Summary\n"
             "- **Placed:** `notes/requirements.md` § Goals → GLOSSARY.md § Terms\n")
        self.assertFails("mapped 2 times")

    def _duplicate_heading(self):
        # Pilot: a source can hold the same `##` heading twice (jds HISTORY has "Phase 3 — names" twice).
        with open(os.path.join(self.before, "docs", "meeting-notes.md"), "a", encoding="utf-8") as f:
            f.write("\n## Hosting costs\n\nStill none in March.\n")
        edit(os.path.join(self.proj, "docs", "HISTORY.md"),
             "  > None, it runs locally. Wrote this down because someone asked twice.\n",
             "  > None, it runs locally. Wrote this down because someone asked twice.\n"
             "- **Archived:** `docs/meeting-notes.md` § Hosting costs → HISTORY.md, text below\n"
             "  > Still none in March.\n")

    def test_a_heading_that_occurs_twice_is_mapped_once_per_occurrence(self):
        self._duplicate_heading()
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_fails_when_the_second_occurrence_of_a_heading_loses_its_text(self):
        self._duplicate_heading()
        edit(os.path.join(self.proj, "docs", "HISTORY.md"), "  > Still none in March.\n", "")
        self.assertFails("Still none in March")

    def test_fails_when_archived_text_is_dropped(self):
        edit(os.path.join(self.proj, "docs", "HISTORY.md"),
             "  > Agreed to look again if the list ever passes 10,000 items.\n", "")
        self.assertFails("10,000 items")

    def test_fails_when_a_placed_target_does_not_exist(self):
        os.remove(os.path.join(self.proj, "docs", "PLAN.md"))
        self.assertFails("PLAN.md")

    def test_fails_when_a_code_file_changes(self):
        edit(os.path.join(self.proj, "src", "app.py"), "import json", "import json  # moved")
        self.assertFails("src/app.py")

    def test_fails_when_claude_md_changes(self):
        edit(os.path.join(self.proj, "CLAUDE.md"), "Python 3", "Python 3.12")
        self.assertFails("CLAUDE.md")

    def test_fails_when_a_file_is_added_outside_docs(self):
        with open(os.path.join(self.proj, "src", "new.py"), "w") as f:
            f.write("x = 1\n")
        self.assertFails("src/new.py")

    def test_fails_when_a_source_doc_is_left_behind(self):
        with open(os.path.join(self.proj, "docs", "roadmap.md"), "w") as f:
            f.write("# Roadmap\n")
        self.assertFails("docs/roadmap.md")

    def test_fails_when_requirements_headings_differ_from_the_template(self):
        edit(os.path.join(self.proj, "docs", "REQUIREMENTS.md"), "## Stretch\n\n_None._\n\n", "")
        self.assertFails("REQUIREMENTS.md")

    def test_fails_when_glossary_or_history_is_missing(self):
        os.remove(os.path.join(self.proj, "docs", "GLOSSARY.md"))
        self.assertFails("GLOSSARY.md")

    def test_fails_when_one_of_two_placed_targets_does_not_exist(self):
        edit(os.path.join(self.proj, "docs", "HISTORY.md"),
             "§ Goals → REQUIREMENTS.md § Summary", "§ Goals → REQUIREMENTS.md § Summary; PLAN.md § 01")
        os.remove(os.path.join(self.proj, "docs", "PLAN.md"))
        edit(os.path.join(self.proj, "docs", "HISTORY.md"), "§ Milestone 1: basics → PLAN.md § 01",
             "§ Milestone 1: basics → REQUIREMENTS.md § In-Scope")
        self.assertFails("§ Goals placed in PLAN.md")


class SkillTest(unittest.TestCase):
    """The SKILL.md itself: templates by reference (D19), approval before writing, docs only."""

    def setUp(self):
        self.assertTrue(os.path.exists(SKILL), "skills/restructure/SKILL.md missing")
        with open(SKILL, encoding="utf-8") as f:
            self.text = f.read()

    def test_frontmatter_names_the_skill(self):
        self.assertRegex(self.text, r"^---\nname: restructure\ndescription: .+\n---\n")

    def test_points_to_each_template_it_writes_and_copies_no_heading(self):
        for doc in ("REQUIREMENTS", "PLAN", "GLOSSARY", "HISTORY", "CONVENTIONS"):
            self.assertIn(f"${{CLAUDE_PLUGIN_ROOT}}/templates/{doc}.md", self.text)
        for doc in ("REQUIREMENTS.md", "PLAN.md", "GLOSSARY.md", "HISTORY.md", "JUMPPOINT.md", "PHASE.md"):
            with open(os.path.join(TEMPLATES, doc), encoding="utf-8") as f:
                sk = re.search(r"```markdown\n(.*?)\n```", f.read(), re.S).group(1)
            for h in re.findall(r"^## [^<\n]+$", sk, re.M):
                self.assertNotIn("\n" + h + "\n", self.text, f"copies template heading {h!r} (D19)")

    def test_runs_the_inventory_script_and_waits_for_approval(self):
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/inventory.py", self.text)
        self.assertRegex(self.text, r"(?i)write nothing (before|until)")

    def test_records_the_mapping_in_the_format_the_check_reads(self):
        self.assertIn("- **Placed:** `<path>` § <heading> → <DOC>.md § <where>", self.text)
        self.assertIn("- **Archived:** `<path>` § <heading> → HISTORY.md, text below", self.text)

    def test_never_changes_code_and_never_reads_history_whole(self):
        self.assertRegex(self.text, r"(?i)never (change|touch|edit)s? (code|a code file)")
        self.assertNotRegex(self.text, r"(?i)read (docs/)?`?HISTORY(\.md)?`? whole")

    def test_safety_check_catches_ignored_and_untracked_sources(self):
        # Pilot (phase 05 task 05): japanese-dictionary-services gitignores its specs/, so a plain
        # `git status --porcelain` shows nothing and step 5 would delete them with no git copy.
        safety = re.search(r"- \*\*Safety:\*\*(.*)", self.text).group(1)
        self.assertIn("git status --porcelain --ignored", safety)
        self.assertRegex(safety, r"(?i)ignored")
        self.assertRegex(safety, r"(?i)untracked")

    def test_mapping_marks_removed_files_git_cannot_recover(self):
        # Pilot run 1 ran the --ignored check but removed the ignored specs without flagging them.
        mapping = self.text.split("### 2. Propose the mapping", 1)[1].split("\n### ", 1)[0]
        self.assertRegex(mapping, r"(?i)which files step 5 will remove, marking each untracked or ignored one")

    def test_ends_with_the_offer_protocol(self):
        last = self.text.rstrip().split("\n### ")[-1]
        self.assertIn("Offer protocol", last)

    def test_is_listed_in_the_plugin_manifest_if_it_lists_skills(self):
        import json
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json")) as f:
            manifest = json.load(f)
        if "skills" in manifest:
            self.assertIn("./skills/restructure", manifest["skills"])


class FlowsIndexRuleTest(unittest.TestCase):
    """R21.2, D36: restructure always writes docs/flows/INDEX.md, `_None._` when missing."""

    def test_skill_writes_the_index_from_its_template(self):
        with open(os.path.join(ROOT, "skills", "restructure", "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertRegex(text, r"(?s)docs/flows/INDEX\.md. is missing.{0,300}FLOWS-INDEX\.md.{0,200}_None\._")


class LayoutTest(unittest.TestCase):
    """inventory.py --layout: whether the project is already in the standard set (a re-run)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = make_fixture(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def layout(self):
        r = run(sys.executable, INVENTORY, "--layout", self.proj)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_ad_hoc_docs_are_not_standard_and_name_what_is_outside(self):
        out = self.layout()
        self.assertEqual(out[0], "not standard")
        self.assertIn("outside: notes/requirements.md", out)
        self.assertIn("missing: docs/REQUIREMENTS.md", out)

    def test_a_restructured_project_is_standard(self):
        restructure_by_hand(self.proj)
        self.assertEqual(self.layout(), ["standard"])

    def test_a_set_without_flows_index_is_not_standard(self):
        restructure_by_hand(self.proj)
        os.remove(os.path.join(self.proj, "docs", "flows", "INDEX.md"))
        self.assertEqual(self.layout(), ["not standard", "missing: docs/flows/INDEX.md"])

    def test_flow_file_names_are_kind_dash_slug_only(self):
        restructure_by_hand(self.proj)
        flows = os.path.join(self.proj, "docs", "flows")
        for name in ("user-sign-in.md", "dev-release.md"):
            with open(os.path.join(flows, name), "w") as f:
                f.write("# F1: x\n")
        self.assertEqual(self.layout(), ["standard"])
        with open(os.path.join(flows, "checkout.md"), "w") as f:
            f.write("# F2: x\n")
        self.assertEqual(self.layout(), ["not standard", "outside: docs/flows/checkout.md"])

    def test_phase_folders_count_as_standard(self):
        restructure_by_hand(self.proj)
        os.makedirs(os.path.join(self.proj, "docs", "phases", "01-basics", "tasks"))
        for p in ("phase.md", "tasks/01-add.md"):
            with open(os.path.join(self.proj, "docs", "phases", "01-basics", p), "w") as f:
                f.write("# x\n\n## A\n\ntext\n")
        self.assertEqual(self.layout(), ["standard"])

    def test_one_stray_source_makes_it_not_standard(self):
        restructure_by_hand(self.proj)
        with open(os.path.join(self.proj, "docs", "ideas.md"), "w") as f:
            f.write("# Ideas\n\nMaybe tags.\n")
        self.assertEqual(self.layout(), ["not standard", "outside: docs/ideas.md"])


class PointerLineTest(unittest.TestCase):
    """jumppoint_line.py: CLAUDE.md gets the JUMPPOINT line once (R12.4, D15)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = make_fixture(self.tmp)
        self.claude = os.path.join(self.proj, "CLAUDE.md")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def add(self):
        r = run(sys.executable, POINTER, self.proj)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def text(self):
        with open(self.claude, encoding="utf-8") as f:
            return f.read()

    def test_adds_the_line_under_the_title_and_keeps_the_rest(self):
        self.assertEqual(self.add(), "added")
        self.assertEqual(self.text(), "# Tasklet\n\n" + LINE + "\n\n"
                         "Python 3, no dependencies. Run the tests with `python3 -m unittest`.\n")

    def test_a_second_run_adds_nothing(self):
        self.add()
        once = self.text()
        self.assertEqual(self.add(), "already there")
        self.assertEqual(self.text(), once)
        self.assertEqual(self.text().count("docs/JUMPPOINT.md"), 1)

    def test_an_existing_pointer_in_other_words_counts(self):
        with open(self.claude, "a") as f:
            f.write("\nStart from docs/JUMPPOINT.md.\n")
        before = self.text()
        self.assertEqual(self.add(), "already there")
        self.assertEqual(self.text(), before)

    def test_creates_claude_md_when_there_is_none(self):
        os.remove(self.claude)
        self.assertEqual(self.add(), "created")
        self.assertEqual(self.text(), LINE + "\n")

    def test_a_file_without_a_title_gets_the_line_first(self):
        with open(self.claude, "w") as f:
            f.write("Use tabs.\n")
        self.add()
        self.assertEqual(self.text(), LINE + "\n\nUse tabs.\n")


# phase 05 task 04: decisions table, glossary, ID map, specs, CLAUDE.md line, mode question.
MIGRATE_MAKE = os.path.join(ROOT, "tests", "make-restructure-migrate-fixture.sh")
MIGRATE_SOURCES = ["CONTEXT.md", "PLAN.md", "specs/import.md", "specs/search.md"]

# A correct restructure of the migrate fixture, written by hand.
M_REQUIREMENTS = """# Kanji Cards: Requirements

_Last updated: 2026-11-25_

## Summary

**Problem:** Flashcards for kanji, from the terminal.
**Users:** Kanji learners.
**Success looks like:** None stated
**Constraints:** None stated

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: Search cards by reading `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Exact match on a reading | _None stated._ | `🔵` |
| R1.2 | Prefix match while typing | _None stated._ | `⬜` |

### R2: Import decks from CSV `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | Import a deck from a CSV file | _None stated._ | `🔵` |

## Stretch

_None._

## Out-of-Scope

_None._

## Non-functional

_None._

## Decisions

- **D1:** Store cards in SQLite.
- **D2:** Readings are typed in kana only.
- **D3:** CSV is the only import format.
- **D4:** Sort search results by frequency.

## Open Questions

_None open._
"""

M_GLOSSARY = """# Kanji Cards: Glossary

_Last updated: 2026-11-25_

## Terms

| Term | Meaning | Avoid |
|---|---|---|
| Card | One kanji with its readings and meanings | |
| Deck | A named set of cards | |
| Reading | How a kanji is pronounced, written in kana | |
"""

M_PLAN = """# Kanji Cards: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md). No task text here; tasks live in `phases/NN-slug/tasks/`.

_Last updated: 2026-11-25_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Search by reading | R1 | none | none | `🟡` |

**Parallel:** none.

## 01: Search by reading

- **Closes:** R1
- **Why here:** the spec in progress
- **Done when:** prefix match works while typing
- **Phase doc:** [phases/01-search-by-reading/phase.md](phases/01-search-by-reading/phase.md)

## Not planned

_None._
"""

M_PHASE = """# Phase 01: Search by reading

_Written 2026-11-25 · closes R1 · checks none · decisions D2, D4 · blocked by: none · status `🟡`_

## Problem Statement

Find cards by typing a reading in kana.

## Solution

Exact match on a reading, then prefix match while typing.

## User Stories

1. As a learner, I want to find a card by its reading, so that I can review it (R1.1, R1.2).

## Implementation Decisions

_None._

## Testing Decisions

_None._

## Out of Scope

_None._

## Further Notes

_None._
"""

M_HISTORY = """# Kanji Cards: History

Append-only, newest at bottom. Not read by default; grep by ID.

## 2026-11-25: Restructured existing docs into the standard set (R1, R2, D1, D2, D3, D4)

- **Placed:** `CONTEXT.md` § Glossary → GLOSSARY.md § Terms
- **Archived:** `CONTEXT.md` § Architecture → HISTORY.md, text below
  > A Node CLI over one SQLite file. No server.
- **Placed:** `PLAN.md` § Roadmap → REQUIREMENTS.md § In-Scope
- **Placed:** `PLAN.md` § Decisions → REQUIREMENTS.md § Decisions; HISTORY.md § this entry
- **Archived:** `specs/import.md` § (intro) → HISTORY.md, text below
  > **Status:** done
- **Archived:** `specs/import.md` § Goal → HISTORY.md, text below
  > Import a deck from a CSV file.
- **Archived:** `specs/import.md` § Acceptance → HISTORY.md, text below
  > - [x] One card per row
  > - [x] The deck is named after the file
- **Placed:** `specs/search.md` § (intro) → phases/01-search-by-reading/phase.md § meta line
- **Placed:** `specs/search.md` § Goal → phases/01-search-by-reading/phase.md § Problem Statement
- **Placed:** `specs/search.md` § Acceptance → phases/01-search-by-reading/phase.md § Solution; REQUIREMENTS.md § In-Scope
- **D1:** Store cards in SQLite. One file, no server to run. Rejected: Postgres, JSON files.
- **D2:** Readings are typed in kana only. Romaji input is ambiguous. Rejected: Accept romaji.
- **D3:** CSV is the only import format. Every deck tool exports it. Rejected: Anki .apkg files.
- **D4:** Sort search results by frequency. Learners want common words first. Rejected: Alphabetical order.
- **ID map:** `D2b` → D4
"""

M_CLAUDE = "# Kanji Cards\n\n" + LINE + "\n\nNode 20, no framework. Run the tests with `npm test`.\n"


def migrate_by_hand(proj):
    for s in MIGRATE_SOURCES:
        os.remove(os.path.join(proj, s))
    os.rmdir(os.path.join(proj, "specs"))
    os.makedirs(os.path.join(proj, "docs", "phases", "01-search-by-reading"))
    os.makedirs(os.path.join(proj, "docs", "flows"))
    for name, text in (("flows/INDEX.md", NONE_INDEX), ("REQUIREMENTS.md", M_REQUIREMENTS), ("GLOSSARY.md", M_GLOSSARY), ("PLAN.md", M_PLAN),
                       ("HISTORY.md", M_HISTORY), ("phases/01-search-by-reading/phase.md", M_PHASE)):
        with open(os.path.join(proj, "docs", name), "w", encoding="utf-8") as f:
            f.write(text)
    with open(os.path.join(proj, "CLAUDE.md"), "w", encoding="utf-8") as f:
        f.write(M_CLAUDE)


class MigrateCheckTest(unittest.TestCase):
    """check-restructure.py on the migrate fixture: decisions, glossary, ID map, specs, CLAUDE.md."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = os.path.join(self.tmp, "proj")
        r = run("bash", MIGRATE_MAKE, self.proj)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.before = os.path.join(self.tmp, "before")
        shutil.copytree(self.proj, self.before)
        migrate_by_hand(self.proj)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def check(self, *extra):
        return run(sys.executable, CHECK, self.before, self.proj, "--templates", TEMPLATES,
                   "--active-spec", "specs/search.md", "--done-spec", "specs/import.md", *extra)

    def assertFails(self, why, *extra):
        r = self.check(*extra)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(why, r.stdout)

    def hist(self, old, new):
        edit(os.path.join(self.proj, "docs", "HISTORY.md"), old, new)

    def req(self, old, new):
        edit(os.path.join(self.proj, "docs", "REQUIREMENTS.md"), old, new)

    def test_the_fixture_has_the_sections_the_task_names(self):
        r = run(sys.executable, INVENTORY, self.before)
        got = [re.sub(r":\d+ § ", " § ", l) for l in r.stdout.splitlines()]
        self.assertEqual(got, [
            "CONTEXT.md § Glossary", "CONTEXT.md § Architecture",
            "PLAN.md § Roadmap", "PLAN.md § Decisions",
            "specs/import.md § (intro)", "specs/import.md § Goal", "specs/import.md § Acceptance",
            "specs/search.md § (intro)", "specs/search.md § Goal", "specs/search.md § Acceptance"])

    def test_passes_on_a_correct_restructure(self):
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS: 4 decision rows are one-line D-ids with their why in HISTORY", r.stdout)
        self.assertIn("PASS: CLAUDE.md has the JUMPPOINT line exactly once", r.stdout)

    def test_fails_when_a_decision_row_has_no_d_id(self):
        self.req("- **D3:** CSV is the only import format.\n", "")
        self.assertFails("D3")

    def test_fails_when_a_decision_keeps_its_table_in_requirements(self):
        self.req("## Decisions\n\n", "## Decisions\n\n| ID | Decision |\n|---|---|\n| D9 | x |\n\n")
        self.assertFails("Decisions holds a table")

    def test_fails_when_a_d_id_has_no_why_in_history(self):
        self.hist("- **D2:** Readings are typed in kana only. Romaji input is ambiguous. Rejected: Accept romaji.\n", "")
        self.assertFails("D2 has no line in HISTORY")

    def test_fails_when_the_why_is_not_carried_over(self):
        self.hist("Romaji input is ambiguous. ", "")
        self.assertFails("D2's why")

    def test_fails_when_an_id_that_does_not_fit_has_no_map_line(self):
        self.hist("- **ID map:** `D2b` → D4\n", "")
        self.assertFails("D2b")

    def test_fails_when_an_id_that_fits_is_renumbered(self):
        self.req("- **D1:** Store", "- **D5:** Store")
        self.hist("- **D1:** Store", "- **D5:** Store")
        self.hist("- **ID map:** `D2b` → D4\n", "- **ID map:** `D2b` → D4\n- **ID map:** `D1` → D5\n")
        self.assertFails("D1 fits the scheme but")

    def test_fails_when_a_glossary_term_is_dropped(self):
        edit(os.path.join(self.proj, "docs", "GLOSSARY.md"), "| Deck | A named set of cards | |\n", "")
        self.assertFails("Deck")

    def test_fails_when_context_md_is_left_in_docs(self):
        with open(os.path.join(self.proj, "docs", "CONTEXT.md"), "w") as f:
            f.write("# Context\n")
        self.assertFails("docs/CONTEXT.md")

    def test_fails_when_the_active_spec_is_archived(self):
        self.hist("- **Placed:** `specs/search.md` § Goal → phases/01-search-by-reading/phase.md § Problem Statement\n",
                  "- **Archived:** `specs/search.md` § Goal → HISTORY.md, text below\n"
                  "  > Find cards by typing a reading in kana.\n")
        self.assertFails("active spec specs/search.md")

    def test_a_target_written_with_its_docs_prefix_counts(self):
        self.hist("→ phases/01-search-by-reading/phase.md § Problem Statement",
                  "→ docs/phases/01-search-by-reading/phase.md § Problem Statement")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    # Pilot (phase 05 task 05) shapes from japanese-dictionary-services' PLAN.md.
    def _before_plan(self, old, new):
        edit(os.path.join(self.before, "PLAN.md"), old, new)

    def test_a_cell_with_two_ids_that_fit_keeps_both(self):
        self._before_plan("| D3 | CSV", "| D5, D6 | Node 20 and ESM everywhere | Same as the CLI | none |\n| D3 | CSV")
        self.req("- **D4:** Sort", "- **D5:** Node 20 everywhere.\n- **D6:** ESM everywhere.\n- **D4:** Sort")
        self.hist("- **D4:** Sort", "- **D5:** Node 20 everywhere. Same as the CLI. Rejected: none.\n"
                  "- **D6:** ESM everywhere. Same as the CLI. Rejected: none.\n- **D4:** Sort")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fails_when_one_of_two_ids_in_a_cell_is_dropped(self):
        self._before_plan("| D3 | CSV", "| D5, D6 | Node 20 and ESM everywhere | Same as the CLI | none |\n| D3 | CSV")
        self.req("- **D4:** Sort", "- **D5:** Node 20 and ESM everywhere.\n- **D4:** Sort")
        self.hist("- **D4:** Sort", "- **D5:** Node 20 and ESM everywhere. Same as the CLI. Rejected: none.\n- **D4:** Sort")
        self.assertFails("D6")

    def _open_decisions(self):
        with open(os.path.join(self.before, "PLAN.md"), "a", encoding="utf-8") as f:
            f.write("\n## Open decisions\n\n| # | Question | Advice |\n|---|---|---|\n| O1 | Which review schedule? | SM-2 |\n")
        self.hist("- **Placed:** `PLAN.md` § Decisions → REQUIREMENTS.md § Decisions; HISTORY.md § this entry\n",
                  "- **Placed:** `PLAN.md` § Decisions → REQUIREMENTS.md § Decisions; HISTORY.md § this entry\n"
                  "- **Placed:** `PLAN.md` § Open decisions → REQUIREMENTS.md § Open Questions\n")

    def test_open_decisions_with_o_ids_stay_open_questions(self):
        self._open_decisions()
        self.req("## Open Questions\n\n_None open._", "## Open Questions\n\n- **O1:** Which review schedule? Advice: SM-2")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fails_when_an_open_decision_is_dropped(self):
        self._open_decisions()
        self.assertFails("O1")

    def test_a_target_with_a_trailing_note_counts(self):
        self.hist("→ phases/01-search-by-reading/phase.md § Problem Statement",
                  "→ phases/01-search-by-reading/phase.md (meta line)")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fails_when_the_active_spec_phase_is_not_in_plan(self):
        edit(os.path.join(self.proj, "docs", "PLAN.md"), "| 01 | Search by reading |", "| 02 | Search by reading |")
        self.assertFails("phase 01")

    def test_fails_when_the_done_spec_becomes_a_phase(self):
        self.hist("- **Archived:** `specs/import.md` § Goal → HISTORY.md, text below\n"
                  "  > Import a deck from a CSV file.\n",
                  "- **Placed:** `specs/import.md` § Goal → phases/01-search-by-reading/phase.md § Solution\n")
        self.assertFails("done spec specs/import.md")

    def test_fails_when_phase_doc_headings_differ_from_the_template(self):
        edit(os.path.join(self.proj, "docs", "phases", "01-search-by-reading", "phase.md"), "## Further Notes\n\n_None._\n", "")
        self.assertFails("phase.md headings")

    def test_fails_when_the_claude_md_line_is_missing(self):
        with open(os.path.join(self.proj, "CLAUDE.md"), "w") as f:
            f.write(open(os.path.join(self.before, "CLAUDE.md")).read())
        self.assertFails("CLAUDE.md has 0 JUMPPOINT lines")

    def test_fails_when_the_claude_md_line_is_there_twice(self):
        with open(os.path.join(self.proj, "CLAUDE.md"), "a") as f:
            f.write("\n" + LINE + "\n")
        self.assertFails("CLAUDE.md has 2 JUMPPOINT lines")

    def test_fails_when_claude_md_changes_beyond_the_line(self):
        edit(os.path.join(self.proj, "CLAUDE.md"), "Node 20", "Node 22")
        self.assertFails("CLAUDE.md changed beyond the JUMPPOINT line")

    def test_a_rerun_passes_when_docs_are_unchanged(self):
        snap = os.path.join(self.tmp, "after-first")
        shutil.copytree(self.proj, snap)
        r = self.check("--unchanged-since", snap)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_a_rerun_fails_when_it_rewrites_docs(self):
        snap = os.path.join(self.tmp, "after-first")
        shutil.copytree(self.proj, snap)
        edit(os.path.join(self.proj, "docs", "GLOSSARY.md"), "A named set", "A set")
        self.assertFails("docs/GLOSSARY.md changed on the re-run", "--unchanged-since", snap)


def log(*events):
    import json
    return "\n".join(json.dumps(e) for e in events) + "\n"


def tool(name, inp):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": inp}]}}


def say(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


class ModeQuestionLogTest(unittest.TestCase):
    """check-restructure.py --log: the grill-requirements mode question ends the run (R12.2)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = os.path.join(self.tmp, "proj")
        run("bash", MIGRATE_MAKE, self.proj)
        self.before = os.path.join(self.tmp, "before")
        shutil.copytree(self.proj, self.before)
        migrate_by_hand(self.proj)
        self.log = os.path.join(self.tmp, "run.log")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def check(self, *events):
        with open(self.log, "w") as f:
            f.write(log(*events))
        return run(sys.executable, CHECK, self.before, self.proj, "--templates", TEMPLATES,
                   "--active-spec", "specs/search.md", "--done-spec", "specs/import.md", "--log", self.log)

    WRITE = tool("Write", {"file_path": "/x/docs/HISTORY.md", "content": "..."})
    LINE_CMD = tool("Bash", {"command": "python3 /p/skills/restructure/scripts/jumppoint_line.py ."})
    ASK = tool("AskUserQuestion", {"questions": [{"question": "Run grill-requirements now? In which mode?",
                                                  "options": [{"label": "Gap-fill (Recommended)"}, {"label": "Full"}]}]})

    def test_passes_when_the_question_is_asked_after_the_docs_and_the_line(self):
        r = self.check(self.WRITE, self.LINE_CMD, self.ASK)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PASS: the grill-requirements mode question was asked", r.stdout)

    def test_a_question_asked_as_text_counts(self):
        r = self.check(self.WRITE, self.LINE_CMD, say("Follow up with grill-requirements: gap-fill or full mode?"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fails_when_the_question_is_never_asked(self):
        r = self.check(self.WRITE, self.LINE_CMD, say("Done."))
        self.assertIn("mode question was not asked", r.stdout)

    def test_fails_when_docs_are_written_after_the_question(self):
        r = self.check(self.LINE_CMD, self.ASK, self.WRITE)
        self.assertIn("mode question was not asked after", r.stdout)


class SkillFinishTest(unittest.TestCase):
    """The SKILL.md steps task 04 adds: decisions, glossary, ID map, specs, CLAUDE.md line, follow-up."""

    def setUp(self):
        with open(SKILL, encoding="utf-8") as f:
            self.text = f.read()
        self.steps = re.findall(r"^### (\d+)\. (.+)$", self.text, re.M)

    def step(self, word):
        for i, (n, title) in enumerate(self.steps):
            if word.lower() in title.lower():
                return i
        self.fail(f"no step titled with {word!r}: {self.steps}")

    def body(self, word):
        n, title = self.steps[self.step(word)]
        return self.text.split(f"### {n}. {title}\n", 1)[1].split("\n### ", 1)[0]

    def test_detects_a_rerun_with_the_layout_check_and_skips_to_the_line(self):
        self.assertIn('scripts/inventory.py" --layout .', self.text)
        self.assertRegex(self.text, r"(?i)re-run")

    def test_turns_a_decisions_table_into_d_ids_with_the_why_in_history(self):
        self.assertIn("- **ID map:** `<old ID>` → <new ID>", self.text)
        # the D-id line shape lives in CONVENTIONS; the skill points there (never restates it)
        self.assertIn("D-id line shape of `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § HISTORY entries",
                      self.text)

    def test_maps_glossary_and_specs(self):
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/templates/PHASE.md", self.text)
        self.assertRegex(self.text, r"(?i)active spec")
        self.assertRegex(self.text, r"(?i)done spec")
        self.assertRegex(self.text, r"(?i)glossary")

    def test_adds_the_claude_md_line_with_the_script(self):
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/jumppoint_line.py", self.body("CLAUDE.md"))
        self.assertNotRegex(self.text, r"never edits README or CLAUDE\.md")

    def test_every_step_has_a_done_when_check(self):
        for n, title in self.steps:
            self.assertIn("Done when", self.body(title), f"step {n} ({title})")

    def test_a_rerun_only_offers_the_claude_md_line(self):
        body = self.body("CLAUDE.md")
        self.assertRegex(body, r"(?i)on a re-run.*offer the line.*only on a yes")
        self.assertRegex(body, r"(?i)declined")

    def test_cites_no_pack_ids_the_target_project_lacks(self):
        self.assertNotRegex(self.text, r"\((D4|X5|D15)\)")

    def test_asks_the_mode_after_the_line_and_before_the_offer(self):
        line, follow, offer = self.step("CLAUDE.md"), self.step("grill-requirements"), self.step("Offer")
        self.assertEqual((follow, offer), (line + 1, line + 2))
        body = self.body("grill-requirements")
        self.assertIn("gap-fill", body)
        self.assertRegex(body, r"(?i)\bfull\b")
        self.assertRegex(body, r"(?i)every run")
        self.assertRegex(body, r"(?i)never skip the question")


if __name__ == "__main__":
    unittest.main()
