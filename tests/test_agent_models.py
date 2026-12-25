"""Agent models (R25, D19, D49, D58, D66): the script that reads a project's override
line, run as the skills run it, and static checks that every agent the pack starts has
a row in CONVENTIONS' table, points to the table and names no model itself.

Run: python3 -m unittest tests/test_agent_models.py
"""
import glob
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "implement-phase", "scripts", "agent_models.py")
CONVENTIONS = os.path.join(ROOT, "templates", "CONVENTIONS.md")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class OverrideLine(unittest.TestCase):
    """R25.3: the models a run prints for a project's REQUIREMENTS."""

    def run_on(self, decisions):
        with tempfile.TemporaryDirectory() as d:
            if decisions is not None:
                os.mkdir(os.path.join(d, "docs"))
                with open(os.path.join(d, "docs", "REQUIREMENTS.md"), "w", encoding="utf-8") as f:
                    f.write("# Requirements\n\n## Decisions\n\n" + decisions + "\n")
            r = subprocess.run([sys.executable, SCRIPT], cwd=d, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout.splitlines()

    DEFAULTS = ["writers: sonnet", "reviewers: opus"]

    def test_no_requirements_or_no_line_gives_the_defaults(self):
        self.assertEqual(self.run_on(None), self.DEFAULTS)
        self.assertEqual(self.run_on("- **D1:** Merge mode: by hand"), self.DEFAULTS)

    def test_override_line_names_both_models(self):
        self.assertEqual(self.run_on("- **D2:** Agent models: writers haiku, reviewers sonnet"),
                         ["writers: haiku", "reviewers: sonnet"])

    def test_the_last_line_wins(self):
        self.assertEqual(self.run_on("- **D2:** Agent models: writers haiku, reviewers sonnet\n"
                                     "- **D3:** Agent models: writers opus, reviewers fable."),
                         ["writers: opus", "reviewers: fable"])

    def test_malformed_line_is_named_and_ignored(self):
        for bad in ("writers haiku", "writers haiku and reviewers opus",
                    "writers haiku, reviewers opus, because cost"):
            with self.subTest(line=bad):
                out = self.run_on(f"- **D2:** Agent models: {bad}")
                self.assertEqual(out[:2], self.DEFAULTS)
                self.assertEqual(len(out), 3)
                self.assertIn(f"ignored `Agent models: {bad}`", out[2])

    def test_malformed_line_leaves_an_earlier_good_one_in_force(self):
        out = self.run_on("- **D2:** Agent models: writers haiku, reviewers sonnet\n"
                          "- **D3:** Agent models: writers opus")
        self.assertEqual(out[:2], ["writers: haiku", "reviewers: sonnet"])
        self.assertTrue(out[2].startswith("ignored `Agent models: writers opus`"))

    def test_prose_is_not_an_override(self):
        prose = ("- **D66:** The agent-models override line reads `Agent models: writers <model>, "
                 "reviewers <model>`.\n"
                 "| R25.3 | Agent models: writers haiku, reviewers haiku | x | `⬜` |\n"
                 "Agent models: writers haiku, reviewers haiku")
        self.assertEqual(self.run_on(prose), self.DEFAULTS)


def agent_rows():
    """§ Agent models' table as {agent: (role, model)}."""
    body = re.search(r"^## Agent models\n(.*?)(?=^## |\Z)", read(CONVENTIONS), re.M | re.S)
    if not body:
        return {}
    rows = re.findall(r"^\| ([^|]+?) \| [^|]+? \| (writer|reviewer) \| `(\w+)` \|$", body.group(1), re.M)
    return {agent: (role, model) for agent, role, model in rows}


def docs():
    """Every Markdown file that can tell Claude to start an agent."""
    return sorted(glob.glob(os.path.join(ROOT, "skills", "**", "*.md"), recursive=True)) + [CONVENTIONS]


def lines(path):
    """The file's lines, frontmatter left out (a description starts nothing)."""
    return re.sub(r"\A---\n.*?\n---\n", "", read(path), flags=re.S).splitlines()


# A line that starts an agent.
STARTS = re.compile(r"(?i)\b(start|brief|spawn|issue|use)\b[^.]*\b(sub-?agents?|merger)\b|"
                    r"\bin (a|one) subagent\b|\bAgent tool\b")
# Mentions that match STARTS and start nothing: the agent's own side of being started.
NOT_A_START = ("**Run in a subagent** (CONVENTIONS", "**From a brief:**",
               "Runs alone or in a subagent", "or in a subagent from a brief",
               "When run in a subagent, that line", "### 4. Spawn both sub-agents",
               "**Passing the model:**")
# Where each agent is started: (file, a phrase on the starting line, the rows it starts).
SITES = [
    ("templates/CONVENTIONS.md", "**On yes:** start one subagent", ["update-jumppoint"]),
    ("skills/implement-phase/SKILL.md", "**Brief one implementer subagent per task", ["implementer"]),
    ("skills/implement-phase/SKILL.md", "merger subagent", ["merger"]),
    ("skills/implement-phase/SKILL.md", "brief one implementer subagent (foreground", ["review fixes"]),
    ("skills/implement-phase/SKILL.md", "**Run update-jumppoint in one subagent**", ["update-jumppoint"]),
    ("skills/tweak/SKILL.md", "**Start one agent to write the change**", ["tweak's writer"]),
    ("skills/review-phase/SKILL.md", "Issue both sub-agent calls", ["Spec reviewer", "Standards reviewer"]),
    ("skills/grill-requirements/SKILL.md", "start one subagent (the Agent tool) for all the flows", ["to-flows"]),
]


class Table(unittest.TestCase):
    """R25.1, D58: writers on Sonnet, reviewers on Opus."""

    def test_rows_and_defaults(self):
        writers = ["update-jumppoint", "implementer", "tweak's writer", "review fixes", "merger", "to-flows"]
        reviewers = ["Spec reviewer", "Standards reviewer"]
        expected = {a: ("writer", "sonnet") for a in writers}
        expected.update({a: ("reviewer", "opus") for a in reviewers})
        self.assertEqual(agent_rows(), expected)


class ScriptDefaults(unittest.TestCase):
    """D19: the script's defaults are a second copy of the table's, so they're compared."""

    def test_defaults_match_the_table(self):
        with tempfile.TemporaryDirectory() as d:
            out = subprocess.run([sys.executable, SCRIPT], cwd=d, capture_output=True,
                                 text=True, check=True).stdout.splitlines()
        table = {f"{role}s: {model}" for role, model in agent_rows().values()}
        self.assertEqual(sorted(out), sorted(table))


class EveryStartMatchesARow(unittest.TestCase):
    """R25.1, R25.2, D19."""

    def test_every_starting_line_is_a_known_site_or_the_offer(self):
        for path in docs():
            rel = os.path.relpath(path, ROOT)
            for line in lines(path):
                if not STARTS.search(line) or any(p in line for p in NOT_A_START):
                    continue
                if any(rel == f and phrase in line for f, phrase, _ in SITES):
                    continue
                with self.subTest(file=rel, line=line[:100]):
                    # A skill's last-step offer: the agent is started by § Offer protocol.
                    self.assertIn("offer protocol", line.lower(), "an agent start with no row")

    def test_each_site_points_to_the_table(self):
        rows = agent_rows()
        for rel, phrase, agents in SITES:
            found = [l for l in lines(os.path.join(ROOT, rel)) if phrase in l]
            with self.subTest(file=rel, site=phrase):
                self.assertEqual(len(found), 1, "the site moved: update SITES")
                self.assertIn("§ Agent models", found[0])
                for agent in agents:
                    self.assertIn(agent, rows)
                    self.assertIn(f"`{agent}`", found[0])

    def test_no_model_named_outside_the_table(self):
        for path in docs():
            text = read(path)
            if path == CONVENTIONS:
                text = re.sub(r"^## Agent models\n.*?(?=^## )", "", text, flags=re.M | re.S)
            with self.subTest(file=os.path.relpath(path, ROOT)):
                self.assertNotRegex(text, r"(?i)\b(sonnet|opus|haiku|fable)\b")


if __name__ == "__main__":
    unittest.main()
