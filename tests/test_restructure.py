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


def restructure_by_hand(proj):
    for s in SOURCES:
        os.remove(os.path.join(proj, s))
    os.rmdir(os.path.join(proj, "notes"))
    for name, text in (("REQUIREMENTS.md", REQUIREMENTS), ("GLOSSARY.md", GLOSSARY),
                       ("PLAN.md", PLAN), ("HISTORY.md", HISTORY)):
        with open(os.path.join(proj, "docs", name), "w", encoding="utf-8") as f:
            f.write(text)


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
        for doc in ("REQUIREMENTS.md", "PLAN.md", "GLOSSARY.md", "HISTORY.md", "JUMPPOINT.md"):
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

    def test_ends_with_the_offer_protocol(self):
        last = self.text.rstrip().split("\n### ")[-1]
        self.assertIn("Offer protocol", last)

    def test_is_listed_in_the_plugin_manifest_if_it_lists_skills(self):
        import json
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json")) as f:
            manifest = json.load(f)
        if "skills" in manifest:
            self.assertIn("./skills/restructure", manifest["skills"])


if __name__ == "__main__":
    unittest.main()
