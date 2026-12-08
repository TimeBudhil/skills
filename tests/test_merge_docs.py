"""merge-docs renumber script (phase 06 task 16, R19.3, R19.4, N6.3), tested at the
script seam: its CLI and its public merge() against a two-set fixture monorepo.

- R19.3: no moved text uses an old ID, and every link in the merged set resolves.
- R19.4: every renumbered ID greps to its line in the one HISTORY map entry.
- N6.3: with the HISTORY write forced to fail, both sources remain.
- Phase numbers, and phase branches when asked, are renamed by the map.

Run: python3 -m unittest tests/test_merge_docs.py
"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAKE = os.path.join(ROOT, "tests", "make-merge-docs-fixture.sh")
SCRIPT = os.path.join(ROOT, "skills", "merge-docs", "scripts", "merge_docs.py")
DATE = "2026-12-07"

# Known-good: worked out by hand from make-merge-docs-fixture.sh. backend keeps R1-R3,
# N1, S1-S2, X1, D1-D4, O1, F1-F2 and phases 01-02, so frontend's IDs start one above.
ID_MAP = {
    "R1": "R4", "R1.1": "R4.1", "R1.2": "R4.2", "R2": "R5", "R2.1": "R5.1",
    "N1": "N2", "N1.1": "N2.1", "S1": "S3", "X1": "X2",
    "D1": "D5", "D2": "D6", "D3": "D7", "O1": "O2",
    "F1": "F3", "F1.1": "F3.1", "F1.2": "F3.2",
}
PHASE_MAP = {"01": "03", "02": "04"}
BRANCH_MAP = {"phase/02-screens": "phase/04-screens",
              "phase/02-screens-t01": "phase/04-screens-t01"}
ID_RE = re.compile(r"\b[RNSXDOF]\d+(?:\.\d+)*\b")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


def load_module():
    spec = importlib.util.spec_from_file_location("merge_docs", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "mono")
        r = run("bash", MAKE, self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.docs = os.path.join(self.repo, "docs")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def merge(self, *extra):
        r = run(sys.executable, SCRIPT, "--root", self.repo, "--keep", "backend/docs",
                "--move", "frontend/docs", "--date", DATE, *extra)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def branches(self):
        out = run("git", "-C", self.repo, "branch", "--format=%(refname:short)").stdout
        return set(out.split())

    def moved_files(self):
        """The merged files that hold only moved text."""
        out = []
        for d in ("phases/04-screens", "flows/user-login.md"):
            p = os.path.join(self.docs, d)
            if os.path.isfile(p):
                out.append(p)
            for base, _, files in os.walk(p):
                out += [os.path.join(base, f) for f in files]
        return out

    def history_map_entry(self):
        hist = read(self.docs, "HISTORY.md")
        start = hist.index(f"## {DATE}: merge-docs")
        return hist[start:]


class RenumberTest(Fixture):
    """R19.3: no moved text uses an old ID; every link resolves."""

    def test_moved_phase_and_flow_files_use_no_old_id(self):
        self.merge()
        files = self.moved_files()
        self.assertGreaterEqual(len(files), 4)
        for p in files:
            used = set(ID_RE.findall(read(p)))
            self.assertFalse(used & set(ID_MAP), f"{p} still uses {used & set(ID_MAP)}")

    def test_moved_rows_in_merged_docs_carry_new_ids_and_kept_rows_keep_theirs(self):
        self.merge()
        req = read(self.docs, "REQUIREMENTS.md")
        for line in ("| R5.1 | Sign in with email (D6) | Session cookie set | `🟡` |",
                     "| R4.2 | Profile page shows the customer (D6) | Name visible | `⬜` |",
                     "### R5: Login `🟡`",
                     "| N2.1 | Keyboard reachable | Tab order test | `⬜` |",
                     "- **S3: Dark mode**",
                     "- **X2: Native apps**",
                     "- **D5:** React.",
                     "- **D7:** _Retired 2026-10-15: replaced by D6._",
                     "- **O2:** Which analytics?",
                     "| R1.1 | Orders table | Migration runs | `✅` |",
                     "- **D1:** Postgres.",
                     "- **S2: Bulk import**"):
            self.assertIn(line, req)
        # Each moved row stays under its own moved ### heading.
        self.assertLess(req.index("### R4: App shell"), req.index("| R4.1 |"))
        self.assertLess(req.index("### R5: Login"), req.index("| R5.1 |"))
        self.assertLess(req.index("### N2: Accessibility"), req.index("| N2.1 |"))
        self.assertIn("- **S2: Bulk import**: CSV import. _Why stretch:_ one-off.\n- **S3: Dark mode**", req)
        hist = read(self.docs, "HISTORY.md")
        self.assertIn("- **D6:** Email magic links. No passwords to leak. Rejected: passwords (D7).", hist)
        self.assertIn("- **D1:** Postgres. Team knows it.", hist)
        flows = read(self.docs, "flows", "INDEX.md")
        self.assertIn("- [F1: Checkout](user-checkout.md)", flows)
        self.assertIn("- [F3: Login](user-login.md)", flows)

    def test_every_relative_link_in_the_merged_set_resolves(self):
        self.merge()
        broken = []
        for base, _, files in os.walk(self.docs):
            for f in files:
                p = os.path.join(base, f)
                for target in LINK_RE.findall(read(p)):
                    if "://" in target or target.startswith("#"):
                        continue
                    path = os.path.normpath(os.path.join(base, target.split("#")[0]))
                    if not os.path.exists(path):
                        broken.append(f"{p}: {target}")
        self.assertEqual(broken, [])

    def test_root_docs_holds_one_standard_set_and_the_sources_are_gone(self):
        self.merge()
        for doc in ("JUMPPOINT.md", "REQUIREMENTS.md", "PLAN.md", "GLOSSARY.md", "HISTORY.md"):
            self.assertTrue(os.path.isfile(os.path.join(self.docs, doc)), doc)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "backend", "docs")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "frontend", "docs")))
        req = read(self.docs, "REQUIREMENTS.md")
        self.assertEqual(req.count("## In-Scope"), 1)
        self.assertEqual(req.count("**Status tags:**"), 1)

    def test_refuses_when_root_docs_exists_and_is_not_a_source(self):
        os.makedirs(self.docs)
        r = run(sys.executable, SCRIPT, "--root", self.repo, "--keep", "backend/docs",
                "--move", "frontend/docs", "--date", DATE)
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(os.path.isdir(os.path.join(self.repo, "frontend", "docs")))


NONE_INDEX = "# Shop: Flows\n\n_Last updated: 2026-12-01_\n\n## Flows\n\n_None._\n"
F_INDEX = ("# Shop: Flows\n\n_Last updated: 2026-12-01_\n\n## Flows\n\n"
           "- **F1** · user · [user-{name}.md](user-{name}.md) · Do {name}\n")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class FlowsIndexTest(Fixture):
    """R21.2, D36: the merged set always has docs/flows/INDEX.md; `_None._` never sits
    beside a flow line; same-named flow files stay two files."""

    def index(self):
        return read(self.docs, "flows", "INDEX.md")

    def test_both_none_leaves_one_none(self):
        write(os.path.join(self.repo, "backend/docs/flows/INDEX.md"), NONE_INDEX)
        write(os.path.join(self.repo, "frontend/docs/flows/INDEX.md"), NONE_INDEX)
        self.merge()
        self.assertEqual(self.index().count("_None._"), 1)

    def test_none_beside_flow_lines_is_dropped(self):
        write(os.path.join(self.repo, "backend/docs/flows/INDEX.md"), NONE_INDEX)
        write(os.path.join(self.repo, "frontend/docs/flows/INDEX.md"), F_INDEX.format(name="login"))
        self.merge()
        self.assertNotIn("_None._", self.index())
        self.assertIn("**F3** · user · [user-login.md]", self.index())

    def test_none_in_the_moved_set_is_dropped_too(self):
        write(os.path.join(self.repo, "backend/docs/flows/INDEX.md"), F_INDEX.format(name="login"))
        write(os.path.join(self.repo, "frontend/docs/flows/INDEX.md"), NONE_INDEX)
        self.merge()
        self.assertNotIn("_None._", self.index())

    def test_neither_set_has_an_index_still_writes_one(self):
        shutil.rmtree(os.path.join(self.repo, "backend/docs/flows"))
        shutil.rmtree(os.path.join(self.repo, "frontend/docs/flows"))
        self.merge()
        text = self.index()
        self.assertIn("## Flows", text)
        self.assertIn("_None._", text)
        self.assertRegex(text, r"(?m)^_Last updated: \d{4}-\d\d-\d\d_$")

    def test_same_named_flow_files_are_not_section_merged(self):
        write(os.path.join(self.repo, "backend/docs/flows/user-pay.md"),
              "# F1: Pay\n\n## Kind\n\nuser\n\n## Steps\n\n1. **F1.1:** Kept step. (R1)\n")
        write(os.path.join(self.repo, "backend/docs/flows/INDEX.md"), F_INDEX.format(name="pay"))
        write(os.path.join(self.repo, "frontend/docs/flows/user-pay.md"),
              "# F1: Pay\n\n## Kind\n\nuser\n\n## Steps\n\n1. **F1.1:** Moved step. (R2)\n")
        write(os.path.join(self.repo, "frontend/docs/flows/INDEX.md"), F_INDEX.format(name="pay"))
        self.merge()
        kept = read(self.docs, "flows", "user-pay.md")
        self.assertIn("Kept step", kept)
        self.assertNotIn("Moved step", kept)
        self.assertEqual(kept.count("## Steps"), 1)
        moved = [f for f in os.listdir(os.path.join(self.docs, "flows"))
                 if f not in ("INDEX.md", "user-pay.md") and "Moved step" in
                 read(self.docs, "flows", f)]
        self.assertEqual(len(moved), 1)
        self.assertRegex(moved[0], r"^user-pay[a-z0-9-]*\.md$")
        self.assertIn("# F3: Pay", read(self.docs, "flows", moved[0]))
        self.assertIn(f"[{moved[0]}]({moved[0]})", self.index())
        self.assertIn("[user-pay.md](user-pay.md)", self.index())

    def test_a_flow_file_name_free_of_clash_keeps_its_name(self):
        self.merge()
        self.assertTrue(os.path.isfile(os.path.join(self.docs, "flows", "user-login.md")))


class MapEntryTest(Fixture):
    """R19.4: every renumbered ID greps to its map line, and the map entry has
    CONVENTIONS § HISTORY entries' shape."""

    HEADING = (f"## {DATE}: merge-docs merged frontend/docs into docs/ with backend/docs, "
               "IDs renumbered (R4–R5, N2, S3, X2, D5–D7, O2, F3, phases 03–04)")

    def test_every_renumbered_id_greps_to_its_map_line(self):
        self.merge()
        hist = read(self.docs, "HISTORY.md")
        self.assertEqual(hist.count(f"## {DATE}: merge-docs"), 1)
        self.assertRegex(hist, rf"\n\n## {DATE}: merge-docs[^\n]*\n\n- \*\*Kept IDs:\*\* ")
        entry = self.history_map_entry()
        for old, new in ID_MAP.items():
            hits = [l for l in entry.splitlines() if l.startswith(f"- **{new}:** was {old} in frontend/docs")]
            self.assertEqual(len(hits), 1, f"{old} → {new}: {hits}")
            self.assertRegex(hits[0], rf"\b{re.escape(old)}\b")
        for old, new in PHASE_MAP.items():
            self.assertIn(f"- **Phase {new}:** was phase {old} in frontend/docs", entry)

    def test_the_map_has_no_line_for_an_id_that_did_not_move(self):
        self.merge()
        pairs = re.findall(r"^- \*\*[RNSXDOF][\d.]+:\*\* was ([RNSXDOF][\d.]+) ", self.history_map_entry(), re.M)
        self.assertEqual(sorted(pairs), sorted(ID_MAP))

    def test_entry_has_the_history_entry_shape(self):
        """Heading `## YYYY-MM-DD: <what happened> (<IDs touched>)`; every line `- **<label>:** <text>`."""
        self.merge()
        entry = self.history_map_entry().strip("\n").split("\n")
        self.assertEqual(entry[0], self.HEADING)
        self.assertEqual(entry[1], "")
        for line in entry[2:]:
            self.assertRegex(line, r"^- \*\*[^*]+:\*\* \S")

    def test_entry_names_no_pack_decision(self):
        """The project's own D-ids are what a bare `D25` means in its HISTORY, so the map entry
        cites none of the pack's decisions."""
        self.merge()
        entry = self.history_map_entry()
        self.assertNotRegex(entry, r"\bD(25|50|51)\b")


class HistoryOrderTest(Fixture):
    """CONVENTIONS § HISTORY entries, merge-docs' exception (D25): the merged HISTORY keeps
    newest at the bottom, both sets' entries interleaved by date, the map entry last."""

    def test_entries_are_in_date_order_with_the_map_last(self):
        self.merge()
        hist = read(self.docs, "HISTORY.md")
        dates = re.findall(r"(?m)^## (\d{4}-\d\d-\d\d):", hist)
        self.assertEqual(dates, ["2026-10-01", "2026-10-02", "2026-10-15", "2026-10-20",
                                 "2026-10-25", DATE])
        self.assertTrue(hist.startswith("# Shop backend: History\n"))
        self.assertEqual(hist.count("Append-only, newest at bottom."), 1)
        self.assertTrue(re.findall(r"(?m)^## .*", hist)[-1].startswith(f"## {DATE}: merge-docs"))


class PhaseTest(Fixture):
    """Phase numbers and, when asked, phase branches are renamed by the map."""

    def test_phase_numbers_move_by_the_map_and_task_numbers_stay(self):
        self.merge()
        self.assertEqual(sorted(os.listdir(os.path.join(self.docs, "phases"))), ["02-api", "04-screens"])
        plan = read(self.docs, "PLAN.md")
        self.assertIn("| 03 | Shell | R4 | none | none | `✅` |", plan)
        self.assertIn("| 04 | Screens | R5, R4.2 | N2 | 03 | `🟡` |", plan)
        self.assertIn("| 02 | API | R2, R3 | N1 | 01 | `🟡` |", plan)
        self.assertIn("## 04: Screens", plan)
        self.assertIn("- **Why here:** needs the shell from phase 03.", plan)
        self.assertIn("[phases/04-screens/phase.md](phases/04-screens/phase.md)", plan)
        self.assertLess(plan.index("## 04: Screens"), plan.index("## Not planned"))
        phase = read(self.docs, "phases", "04-screens", "phase.md")
        self.assertIn("# Phase 04: Screens", phase)
        self.assertIn("· blocked by: 03 ·", phase)
        task = read(self.docs, "phases", "04-screens", "tasks", "02-profile.md")
        self.assertIn("**Blocked by:** 01", task)
        hist = read(self.docs, "HISTORY.md")
        self.assertIn("## 2026-10-25: Phase 03 Shell archived (R4.1)", hist)
        self.assertIn("## 2026-10-20: Phase 01 Schema archived (R1)", hist)

    def test_without_the_flag_branches_and_their_mentions_stay(self):
        self.merge()
        self.assertTrue(set(BRANCH_MAP) <= self.branches())
        task = read(self.docs, "phases", "04-screens", "tasks", "01-login.md")
        self.assertIn("(branch `phase/02-screens-t01`)", task)
        self.assertNotIn("**Branch ", self.history_map_entry())

    def test_with_the_flag_moved_phase_branches_are_renamed_and_kept_ones_stay(self):
        self.merge("--rename-branches")
        names = self.branches()
        self.assertTrue(set(BRANCH_MAP.values()) <= names, names)
        self.assertFalse(set(BRANCH_MAP) & names, names)
        self.assertTrue({"phase/02-api", "phase/02-api-t01"} <= names)
        wt = run("git", "-C", os.path.join(self.repo, ".worktrees", "02-screens-t01"),
                 "branch", "--show-current").stdout.strip()
        self.assertEqual(wt, "phase/04-screens-t01")
        task = read(self.docs, "phases", "04-screens", "tasks", "01-login.md")
        self.assertIn("(branch `phase/04-screens-t01`)", task)
        entry = self.history_map_entry()
        for old, new in BRANCH_MAP.items():
            self.assertIn(f"- **Branch {new}:** was {old}", entry)

    def test_with_the_flag_a_phase_folder_in_both_sets_is_refused(self):
        b = os.path.join(self.repo, "backend", "docs", "phases")
        os.rename(os.path.join(b, "02-api"), os.path.join(b, "02-screens"))
        r = run(sys.executable, SCRIPT, "--root", self.repo, "--keep", "backend/docs",
                "--move", "frontend/docs", "--date", DATE, "--rename-branches")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("02-screens", r.stderr)
        self.assertTrue(os.path.isdir(os.path.join(self.repo, "frontend", "docs")))
        self.assertTrue(set(BRANCH_MAP) <= self.branches())


class SafeDeleteTest(Fixture):
    """N6.3: with the HISTORY write forced to fail, both sources remain."""

    def assert_untouched(self):
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "backend", "docs", "HISTORY.md")))
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "frontend", "docs", "HISTORY.md")))
        self.assertFalse(os.path.exists(self.docs))
        self.assertEqual(run("git", "-C", self.repo, "status", "--porcelain").stdout, "")
        self.assertTrue(set(BRANCH_MAP) <= self.branches())

    def test_a_history_write_that_raises_leaves_both_sources(self):
        def broken(path, text):
            raise OSError("disk full")
        mod = load_module()
        with mock.patch.object(mod, "append_text", broken), self.assertRaises(mod.MergeError):
            mod.merge(self.repo, "backend/docs", "frontend/docs", date=DATE, rename_branches=True)
        self.assert_untouched()

    def test_a_history_write_that_silently_drops_the_entry_leaves_both_sources(self):
        mod = load_module()
        with mock.patch.object(mod, "append_text", lambda path, text: None), self.assertRaises(mod.MergeError):
            mod.merge(self.repo, "backend/docs", "frontend/docs", date=DATE, rename_branches=True)
        self.assert_untouched()

    def test_a_failed_later_branch_rename_undoes_the_earlier_ones(self):
        """D51, N6.3: when one rename fails, the renames before it are rolled back, so the
        branches are as they were and both sources remain."""
        git = ["git", "-C", self.repo]
        run(*git, "branch", "phase/04-screens-t01", "phase/02-api")  # the second rename's target
        r = run(sys.executable, SCRIPT, "--root", self.repo, "--keep", "backend/docs",
                "--move", "frontend/docs", "--date", DATE, "--rename-branches")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("phase/02-screens-t01", r.stderr)
        names = self.branches()
        self.assertTrue(set(BRANCH_MAP) <= names, names)
        self.assertNotIn("phase/04-screens", names)
        run(*git, "branch", "-D", "phase/04-screens-t01")
        self.assert_untouched()


if __name__ == "__main__":
    unittest.main()
