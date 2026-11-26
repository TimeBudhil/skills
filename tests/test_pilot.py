"""Pilot checks (phase 05 task 05: N5.1, N2.1), tested at the D20 seam: the docs a run leaves.

tests/check-pilot.py trace <root> [R-id]  - grepping one R-id finds its row (with its status),
                                            its phase and its tasks
tests/check-pilot.py compare <a> <b>      - two runs' docs have the same files, headings and ID scheme

Run: python3 -m unittest tests/test_pilot.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "tests", "check-pilot.py")

# Known-good: a small project in the standard layout, written by hand.
DOCS = {
    "REQUIREMENTS.md": """# Demo: Requirements

## Summary

**Problem:** demo.

## In-Scope

### R1: Search `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Search by kana | たなか finds 田中 | `🔵` |
| R1.2 | Search by English | tanaka finds 田中 | `⬜` |

## Stretch

- **S1: Dark mode**: later.

## Out-of-Scope

- **X1: Accounts**: not here.

## Non-functional

### N1: Speed `⬜`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | Fast | Under 200 ms | `⬜` |

## Decisions

- **D1:** Postgres is the source of truth.

## Open Questions

- **O1:** Which tokenizer?
""",
    "PLAN.md": """# Demo: Plan

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Search | R1.1, R1.2 | N1 | none | `🟡` |

## 01: Search

- **Closes:** R1.1, R1.2

## Not planned

_None._
""",
    "phases/01-search/phase.md": """# Phase 01: Search

_closes R1.1, R1.2_

## Problem Statement

Search.
""",
    "phases/01-search/tasks/01-kana.md": """# 01: Kana search

**Blocked by:** None (can start immediately)

**Covers:** R1.1

**Status:** `🔵` built, not verified (branch `x`)
""",
    "GLOSSARY.md": "# Demo: Glossary\n\n## Terms\n\n| Term | Meaning | Avoid |\n|---|---|---|\n",
    "HISTORY.md": "# Demo: History\n\nAppend-only, newest at bottom. Not read by default; grep by ID.\n",
}


def run(*args):
    return subprocess.run([sys.executable, CHECK, *args], capture_output=True, text=True)


def write(root, docs):
    for rel, text in docs.items():
        p = os.path.join(root, "docs", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)


def edit(root, rel, old, new):
    p = os.path.join(root, "docs", rel)
    with open(p, encoding="utf-8") as f:
        text = f.read()
    assert old in text, (rel, old)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text.replace(old, new))


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        write(self.tmp, DOCS)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_finds_row_status_phase_and_task(self):
        r = run("trace", self.tmp, "R1.1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("status `🔵`", r.stdout)
        self.assertIn("phases/01-search/tasks/01-kana.md", r.stdout)

    def test_picks_an_r_id_a_task_covers_when_none_is_given(self):
        r = run("trace", self.tmp)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("R1.1", r.stdout)

    def test_fails_when_no_task_covers_it(self):
        r = run("trace", self.tmp, "R1.2")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("no task", r.stdout)

    def test_fails_when_no_phase_names_it(self):
        edit(self.tmp, "PLAN.md", "R1.1, R1.2", "R1.2")  # the table row and the Closes line
        edit(self.tmp, "phases/01-search/phase.md", "_closes R1.1, R1.2_", "_closes R1.2_")
        r = run("trace", self.tmp, "R1.1")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("no phase", r.stdout)

    def test_fails_when_the_row_has_no_status_tag(self):
        edit(self.tmp, "REQUIREMENTS.md", "| tanaka finds 田中 | `⬜` |", "| tanaka finds 田中 | ⬜ |")
        edit(self.tmp, "REQUIREMENTS.md", "| たなか finds 田中 | `🔵` |", "| たなか finds 田中 | done |")
        r = run("trace", self.tmp, "R1.1")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("status", r.stdout)


class CompareTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.a, self.b = os.path.join(self.tmp, "a"), os.path.join(self.tmp, "b")
        write(self.a, DOCS)
        write(self.b, DOCS)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_passes_on_identical_docs(self):
        r = run("compare", self.a, self.b)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_different_wording_and_more_rows_still_pass(self):
        edit(self.b, "REQUIREMENTS.md", "Search by kana", "Find a name by its kana reading")
        edit(self.b, "REQUIREMENTS.md", "| R1.2 | Search by English | tanaka finds 田中 | `⬜` |",
             "| R1.2 | Search by English | tanaka finds 田中 | `⬜` |\n| R1.3 | Search by romaji | x | `⬜` |")
        r = run("compare", self.a, self.b)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("R1.3", r.stdout)  # reported, not failed

    def test_fails_when_a_heading_differs(self):
        edit(self.b, "REQUIREMENTS.md", "## Stretch\n", "## Nice to have\n")
        r = run("compare", self.a, self.b)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("REQUIREMENTS.md", r.stdout)

    def test_fails_when_a_doc_exists_in_one_run_only(self):
        os.remove(os.path.join(self.b, "docs", "GLOSSARY.md"))
        r = run("compare", self.a, self.b)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("GLOSSARY.md", r.stdout)

    def test_fails_when_the_id_scheme_differs(self):
        edit(self.b, "REQUIREMENTS.md", "- **X1: Accounts**", "- **OUT1: Accounts**")
        r = run("compare", self.a, self.b)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("ID scheme", r.stdout)

    def test_fails_when_requirement_ids_are_not_dotted_in_one_run(self):
        edit(self.b, "REQUIREMENTS.md", "| R1.2 |", "| R12 |")
        r = run("compare", self.a, self.b)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("ID scheme", r.stdout)


if __name__ == "__main__":
    unittest.main()
