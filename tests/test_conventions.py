"""Static checks on CONVENTIONS and README for phase 06 task 01:
the F prefix and docs/flows/ (R2.8), § Dev flow and its override rule (R2.9, D39, D49),
the new-window warning (R2.10), the free-text re-pitch rule (R20.2, D26) and the
offer protocol's implement-phase exception and two-step relay (D30, D48).

Run: python3 -m unittest tests/test_conventions.py
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVENTIONS = os.path.join(ROOT, "templates", "CONVENTIONS.md")
README = os.path.join(ROOT, "README.md")
PHASE_GIT = os.path.join(ROOT, "skills", "implement-phase", "scripts", "phase_git.py")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def section(text, heading):
    text = re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.M | re.S)
    m = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def new_window_warning(text):
    """A sentence saying a new window sees the next step only after the phase PR is merged."""
    for sentence in re.split(r"(?<=[.!])\s", text):
        s = sentence.lower()
        if "new window" in s and "merged" in s and "jumppoint" in s and "only after" in s:
            return True
    return False


class FlowsInConventions(unittest.TestCase):
    """R2.8: the F prefix and docs/flows/."""

    def test_id_table_has_f_row(self):
        ids = section(read(CONVENTIONS), "IDs")
        row = re.search(r"^\| `F` \|(.*)$", ids, re.M)
        self.assertIsNotNone(row, "no `F` row in the ID table")
        self.assertIn("F1.1", row.group(1))
        self.assertIn("unique across all flow files", row.group(1))

    def test_layout_names_docs_flows(self):
        layout = section(read(CONVENTIONS), "Layout")
        self.assertIn("docs/flows/", layout)
        self.assertIn("docs/flows/INDEX.md", layout)


class DevFlow(unittest.TestCase):
    """R2.9, R2.10, D39, D40, D43, D45, D49."""

    def setUp(self):
        self.body = section(read(CONVENTIONS), "Dev flow")
        self.assertIsNotNone(self.body, "CONVENTIONS has no `## Dev flow` section")

    def test_names_every_command_of_implement_phase_script(self):
        # The script's own command list is the source of truth for the git steps it takes.
        m = re.search(r'add_argument\("command", choices=\[(.*?)\]', read(PHASE_GIT))
        commands = re.findall(r'"(\w+)"', m.group(1))
        self.assertGreaterEqual(len(commands), 6)
        for cmd in commands:
            with self.subTest(command=cmd):
                self.assertIn(f"`{cmd}`", self.body)
        self.assertIn("--fixes", self.body)

    def test_names_the_branch_rules(self):
        for phrase in ("phase/NN-slug", "phase/NN-slug-tNN", ".worktrees/", "from the default branch"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.body)

    def test_names_jumppoint_attribution_and_merge_mode_steps(self):
        self.assertRegex(self.body, r"update-jumppoint.*phase branch")
        self.assertRegex(self.body, r"attribution (check )?script")
        self.assertIn("merge mode", self.body.lower())

    def test_steps_are_numbered_and_name_their_d_ids(self):
        steps = re.findall(r"^(\d+)\. (.*)$", self.body, re.M)
        self.assertGreaterEqual(len(steps), 7)
        for num, text in steps:
            with self.subTest(step=num):
                self.assertRegex(text, r"\(D\d+(, D\d+)*\)")

    def test_override_rule(self):
        self.assertIn("docs/flows/dev-", self.body)
        self.assertRegex(self.body, r"replaces the (default )?steps it covers")

    def test_merge_mode_wording(self):
        self.assertIn("`Merge mode: `", self.body)
        for value in ("`by hand`", "`push + PR`", "`push + watch CI + merge`"):
            with self.subTest(value=value):
                self.assertIn(value, self.body)
        self.assertIn("last match wins", self.body)
        self.assertRegex(self.body, r"no merge-mode decision.*`by hand`")

    def test_three_places_name_the_same_modes(self):
        """D49: the modes in § Dev flow, grill-requirements' step 7 grep and phase_git.MODES agree,
        and grill's grep matches the decision line phase_git reads."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("phase_git", PHASE_GIT)
        pg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pg)
        conv = re.search(r"\*\*Merge mode\.\*\*.*?exactly one of (.*?)\. The last", self.body, re.S).group(1)
        self.assertEqual(tuple(re.findall(r"`([^`]+)`", conv)), pg.MODES)
        grill = read(os.path.join(ROOT, "skills", "grill-requirements", "SKILL.md"))
        pattern = re.search(r"grep -nE '([^']*Merge mode: [^']+)'", grill).group(1)
        alts = re.search(r"\((.*)\)", pattern).group(1).split("|")
        self.assertEqual(tuple(a.replace("\\+", "+") for a in alts), pg.MODES)
        for mode in pg.MODES:
            line = f"- **D7:** Merge mode: {mode}"
            self.assertRegex(line, pattern)
            self.assertEqual(pg.MODE_RE.search(line).group(1), mode)

    def test_grill_grep_matches_only_decision_lines(self):
        """The existing-decision grep is phase_git's MODE_RE: a D-id line, not prose."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("phase_git", PHASE_GIT)
        pg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pg)
        grill = read(os.path.join(ROOT, "skills", "grill-requirements", "SKILL.md"))
        pattern = re.search(r"grep -nE '([^']+)' docs/REQUIREMENTS\.md", grill).group(1)
        pattern = pattern.replace("[0-9]", r"\d")
        self.assertTrue(pattern.startswith(pg.MODE_RE.pattern.split("(")[0]), pattern)
        self.assertRegex("- **D7:** Merge mode: push + PR", pattern)
        self.assertNotRegex("| D49 | Merge mode: by hand | prose |", pattern)
        self.assertNotRegex("See Merge mode: by hand in § Dev flow", pattern)

    def test_new_window_warning_in_dev_flow(self):
        self.assertTrue(new_window_warning(self.body))

    def test_new_window_warning_in_readme(self):
        self.assertTrue(new_window_warning(read(README)))


class FreeTextRepitch(unittest.TestCase):
    """R20.2, D26: `/huh`, `/wait-what` or `?` as a free-text answer re-pitches the question."""

    def test_rule(self):
        body = section(read(CONVENTIONS), "Free-text answers")
        self.assertIsNotNone(body, "CONVENTIONS has no `## Free-text answers` section")
        for token in ("`/huh`", "`/wait-what`", "`?`"):
            with self.subTest(token=token):
                self.assertIn(token, body)
        self.assertIn("what prompted it", body)
        self.assertIn("each option's consequence", body)
        self.assertIn("ask it again", body)


class MergeDocsExceptions(unittest.TestCase):
    """D25, R19.3: merge-docs renumbers the moved set's IDs, its HISTORY included, which
    § IDs and § HISTORY entries name as an explicit exception."""

    def test_ids_section_names_the_exception(self):
        body = section(read(CONVENTIONS), "IDs")
        self.assertRegex(body, r"merge-docs' exception\*\* \(D25\)")
        self.assertRegex(body, r"HISTORY included")

    def test_history_section_names_the_exception(self):
        body = section(read(CONVENTIONS), "HISTORY entries")
        self.assertRegex(body, r"merge-docs' exception\*\* \(D25\)")
        self.assertRegex(body, r"by date")
        self.assertRegex(body, r"newest (stays )?at the bottom")


class OfferProtocolExceptions(unittest.TestCase):
    """D30: implement-phase's exception; D48: the two-step relay."""

    def setUp(self):
        self.body = section(read(CONVENTIONS), "Offer protocol")

    def test_implement_phase_exception(self):
        self.assertRegex(self.body, r"implement-phase.*(doesn't ask|without asking)")
        self.assertRegex(self.body, r"commit\w* JUMPPOINT on the phase branch")

    def test_two_step_relay(self):
        self.assertIn("proposed next step", self.body)
        self.assertIn("SendMessage", self.body)
        self.assertRegex(self.body, r"same subagent")
        self.assertRegex(self.body, r"answer.*not the proposal|proposal.*as the suggested answer")

    def test_brief_asks_for_the_proposal_first(self):
        """The step 3 brief matches step 4: proposal first, wait, then the one line."""
        brief = re.search(r"^\s*> (.*)$", self.body, re.M).group(1)
        self.assertIn("proposed next step", brief)
        self.assertRegex(brief, r"wait for (my|the) answer")
        self.assertRegex(brief, r"first.*proposed next step.*then.*one line")


if __name__ == "__main__":
    unittest.main()
