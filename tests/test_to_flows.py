"""to-flows (R21.1-R21.3, D36-D38), tested at two seams (D47): its flows script on
fixture docs/ folders, and static rules on its SKILL.md.

Run: python3 -m unittest tests/test_to_flows.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "to-flows", "scripts", "flows.py")
SKILL = os.path.join(ROOT, "skills", "to-flows", "SKILL.md")

SIGN_IN = """# F1: Sign in

_Last updated: 2026-01-02_

## Kind

user

## Trigger

A visitor opens the app without a session.

## Steps

1. **F1.1:** The visitor enters email and password (R1.1)
2. **F1.2:** _Retired 2026-01-02._
3. **F1.3:** The app opens the dashboard (R1.2, D1)

## End state

The user is signed in and sees the dashboard.
"""

RELEASE = """# F3: Release

_Last updated: 2026-01-02_

## Kind

dev

## Trigger

A phase branch is merged.

## Steps

1. **F3.1:** CI builds and tags the release (D2)

## End state

A tagged release exists.
"""

INDEX_TWO = """# Fixture: Flows

_Last updated: 2026-01-02_

## Flows

- **F1** · user · [user-sign-in.md](user-sign-in.md) · signing in
- **F3** · dev · [dev-release.md](dev-release.md) · shipping a release
"""

INDEX_NONE = """# Fixture: Flows

_Last updated: 2026-01-02_

## Flows

_None._
"""


def project(files):
    """A temp project with docs/<rel> for each {rel: text}; returns its docs/ path."""
    d = tempfile.mkdtemp()
    docs = os.path.join(d, "docs")
    os.makedirs(docs)
    for rel, text in files.items():
        path = os.path.join(docs, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return docs


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


GOOD = {"flows/user-sign-in.md": SIGN_IN, "flows/dev-release.md": RELEASE, "flows/INDEX.md": INDEX_TWO}


class NextFreeFlowId(unittest.TestCase):
    """D37: a new flow takes one more than the highest F number in docs/flows/ and HISTORY."""

    def test_no_flows_yet_gives_f1(self):
        p = run("next", project({"REQUIREMENTS.md": "# R\n"}))
        self.assertEqual((p.returncode, p.stdout.strip()), (0, "F1"), p.stderr)

    def test_counts_every_flow_file_not_just_the_last(self):
        p = run("next", project(GOOD))
        self.assertEqual(p.stdout.strip(), "F4", p.stderr)

    def test_counts_retired_flows_only_history_still_has(self):
        docs = project({**GOOD, "HISTORY.md": "## 2026-01-03: dropped (F7)\n\n- **F7:** retired.\n"})
        self.assertEqual(run("next", docs).stdout.strip(), "F8")

    def test_ignores_words_that_only_look_like_ids(self):
        docs = project({**GOOD, "HISTORY.md": "Press F12 in FOO9 or AF20.\n"})
        # F12 is a bare F-id shape and counts (never reuse beats a false gap); AF20, FOO9 don't.
        self.assertEqual(run("next", docs).stdout.strip(), "F13")


class NextFreeStep(unittest.TestCase):
    """FLOW template: a new step in an updated flow takes the next free F<n>.<m>, retired counted."""

    def test_next_step_counts_retired_steps(self):
        p = run("next-step", project(GOOD), "F1")
        self.assertEqual((p.returncode, p.stdout.strip()), (0, "F1.4"), p.stderr)

    def test_unknown_flow_is_refused(self):
        p = run("next-step", project(GOOD), "F9")
        self.assertEqual(p.returncode, 2)
        self.assertIn("F9", p.stderr)


class Check(unittest.TestCase):
    """R21.1, R21.2: every flow file matches the FLOW template and INDEX has its line."""

    def problems(self, files):
        p = run("check", project(files))
        return p.returncode, p.stdout

    def test_valid_set_passes(self):
        code, out = self.problems(GOOD)
        self.assertEqual(code, 0, out)
        self.assertIn("ok: 2 flows", out)

    def test_no_flows_needs_index_saying_none(self):
        self.assertEqual(self.problems({"flows/INDEX.md": INDEX_NONE})[0], 0)
        code, out = self.problems({"REQUIREMENTS.md": "# R\n"})
        self.assertEqual(code, 1)
        self.assertIn("INDEX.md", out)

    def test_flow_missing_from_index_fails(self):
        index = INDEX_TWO.replace("- **F3** · dev · [dev-release.md](dev-release.md) · shipping a release\n", "")
        code, out = self.problems({**GOOD, "flows/INDEX.md": index})
        self.assertEqual(code, 1)
        self.assertIn("F3", out)

    def test_index_none_with_flows_fails(self):
        code, _ = self.problems({**GOOD, "flows/INDEX.md": INDEX_NONE})
        self.assertEqual(code, 1)

    def test_index_must_be_sorted_by_f_id(self):
        lines = INDEX_TWO.splitlines()
        lines[-1], lines[-2] = lines[-2], lines[-1]
        code, out = self.problems({**GOOD, "flows/INDEX.md": "\n".join(lines) + "\n"})
        self.assertEqual(code, 1)
        self.assertIn("sorted", out)

    def test_heading_renamed_or_added_fails(self):
        for bad in (SIGN_IN.replace("## End state", "## Result"),
                    SIGN_IN.replace("## Trigger", "## Notes\n\nx\n\n## Trigger")):
            with self.subTest(bad=bad[:0]):
                code, out = self.problems({**GOOD, "flows/user-sign-in.md": bad})
                self.assertEqual(code, 1)
                self.assertIn("headings", out)

    def test_step_without_r_or_d_id_fails(self):
        bad = SIGN_IN.replace("(R1.1)", "")
        code, out = self.problems({**GOOD, "flows/user-sign-in.md": bad})
        self.assertEqual(code, 1)
        self.assertIn("F1.1", out)

    def test_step_numbered_out_of_order_fails(self):
        bad = SIGN_IN.replace("**F1.3:**", "**F1.4:**")
        code, out = self.problems({**GOOD, "flows/user-sign-in.md": bad})
        self.assertEqual(code, 1)
        self.assertIn("F1.4", out)

    def test_step_of_another_flow_fails(self):
        bad = SIGN_IN.replace("**F1.3:**", "**F2.3:**")
        self.assertEqual(self.problems({**GOOD, "flows/user-sign-in.md": bad})[0], 1)

    def test_kind_must_match_file_name(self):
        bad = SIGN_IN.replace("## Kind\n\nuser", "## Kind\n\ndev")
        code, out = self.problems({**GOOD, "flows/user-sign-in.md": bad})
        self.assertEqual(code, 1)
        self.assertIn("kind", out)

    def test_duplicate_f_id_across_files_fails(self):
        dup = SIGN_IN.replace("F1", "F3")
        index = INDEX_TWO.replace("**F1** · user · [user-sign-in.md]", "**F3** · user · [user-sign-in.md]")
        code, out = self.problems({**GOOD, "flows/user-sign-in.md": dup, "flows/INDEX.md": index})
        self.assertEqual(code, 1)
        self.assertIn("F3", out)

    def test_bad_file_name_fails(self):
        files = dict(GOOD)
        files["flows/Sign_In.md"] = files.pop("flows/user-sign-in.md")
        self.assertEqual(self.problems(files)[0], 1)


def skill_text():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


class SkillRules(unittest.TestCase):
    """Static rules on skills/to-flows/SKILL.md."""

    def setUp(self):
        self.text = skill_text()

    def test_frontmatter_names_the_skill(self):
        self.assertRegex(self.text, r"\A---\nname: to-flows\ndescription: .+\n---\n")

    def test_writes_from_the_templates(self):
        self.assertIn("templates/FLOW.md", self.text)
        self.assertIn("templates/FLOWS-INDEX.md", self.text)

    def test_takes_ids_from_the_script(self):
        self.assertIn("skills/to-flows/scripts/flows.py", self.text)
        for cmd in ("next", "next-step", "check"):
            self.assertRegex(self.text, rf'python3 "\$F" {cmd} docs')

    def test_three_sources_and_a_brief(self):
        for word in ("description", "wireframe", "prototype", "brief"):
            self.assertIn(word, self.text)

    def test_brief_mode_asks_nothing(self):
        self.assertRegex(self.text, r"(?i)from a brief[^\n]*never asks?")

    def test_brief_mode_replies_one_line(self):
        self.assertRegex(self.text, r"(?i)exactly one line")

    def test_update_keeps_f_ids(self):
        self.assertRegex(self.text, r"(?i)keeps? (its|their) (F-id|numbers)")

    def test_alone_ends_with_offer_protocol(self):
        self.assertIn("§ Offer protocol", self.text)

    def test_free_text_rule_pointer(self):
        self.assertIn("§ Free-text answers", self.text)

    def test_no_outside_skill(self):
        """N3.2: only pack skills are named; no outside plugin."""
        self.assertNotRegex(self.text, r"(?i)mattpocock|superpowers|anthropic-skills")
        pack = set(os.listdir(os.path.join(ROOT, "skills")))
        named = set(re.findall(r"\b([a-z]+(?:-[a-z]+)+)\b skill", self.text))
        self.assertLessEqual(named, pack, named - pack)

    def test_requirements_read_by_grep_only(self):
        self.assertRegex(self.text, r"(?i)REQUIREMENTS[^\n]*never (read )?it whole|never read it whole")


if __name__ == "__main__":
    unittest.main()
