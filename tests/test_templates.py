"""Static checks on the phase 06 task 02 templates: VISUAL-IDENTITY (R18.1, N1.6, D34),
FLOW (R21.1, D36, D37), FLOWS-INDEX (R21.2) and the JUMPPOINT doc index rows
for flows/INDEX.md and VISUAL-IDENTITY.md (R18.3, R21.6).

Run: python3 -m unittest tests/test_templates.py
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(ROOT, "templates")


def read(name):
    with open(os.path.join(TEMPLATES, name), encoding="utf-8") as f:
        return f.read()


def rules(text):
    m = re.search(r"^## Rules\n(.*?)(?=^## )", text, re.M | re.S)
    return m.group(1) if m else ""


def skeleton(text):
    m = re.search(r"^## Skeleton\n\n```markdown\n(.*?)\n```", text, re.M | re.S)
    return m.group(1) if m else ""


def h2(text):
    return re.findall(r"^## (.+)$", text, re.M)


class CommonShape(unittest.TestCase):
    """Every new template follows the shape of the others: Rules, then a fenced Skeleton,
    pointing to CONVENTIONS for the shared rules (D19)."""

    def test_rules_and_skeleton(self):
        for name in ("VISUAL-IDENTITY.md", "FLOW.md", "FLOWS-INDEX.md"):
            with self.subTest(template=name):
                text = read(name)
                self.assertIn("`CONVENTIONS.md`", rules(text))
                self.assertTrue(skeleton(text), "no fenced markdown skeleton")
                for label in ("Written by:", "Read by:", "Headings:"):
                    self.assertIn(f"**{label}**", rules(text))


class VisualIdentity(unittest.TestCase):
    """R18.1, N1.6, D34."""

    def setUp(self):
        self.text = read("VISUAL-IDENTITY.md")

    def test_fixed_headings(self):
        self.assertEqual(h2(skeleton(self.text)),
                         ["Principles", "Tokens", "Layout", "How it was picked"])
        self.assertRegex(rules(self.text), r"headings.*fixed")

    def test_tokens_cover_colour_type_spacing(self):
        body = re.search(r"^## Tokens\n(.*?)(?=^## )", skeleton(self.text), re.M | re.S).group(1)
        for word in ("Colour", "Type", "Spacing"):
            with self.subTest(token=word):
                self.assertIn(word, body)

    def test_budget_rule_60_lines(self):
        self.assertRegex(rules(self.text), r"\*\*Budget:\*\* at most 60 lines \(N1\.6\)")

    def test_optional(self):
        self.assertRegex(rules(self.text), r"[Oo]ptional")

    def test_skeleton_fits_budget(self):
        self.assertLessEqual(len(skeleton(self.text).splitlines()), 60)


class Flow(unittest.TestCase):
    """R21.1, D36, D37."""

    def setUp(self):
        self.text = read("FLOW.md")
        self.skel = skeleton(self.text)

    def test_file_naming_rule(self):
        r = rules(self.text)
        self.assertIn("docs/flows/<kind>-<slug>.md", r)
        for kind in ("`user`", "`dev`"):
            self.assertIn(kind, r)
        self.assertIn("one flow per file", r.lower())

    def test_fixed_headings(self):
        self.assertEqual(h2(self.skel), ["Kind", "Trigger", "Steps", "End state"])
        self.assertRegex(self.skel, r"^# F<n>: ")

    def test_f_id_rule(self):
        r = rules(self.text)
        self.assertRegex(r, r"next free.*across all flow files")
        self.assertIn("D37", r)

    def test_step_rule(self):
        r = rules(self.text)
        self.assertIn("F<n>.<m>", r)
        self.assertRegex(r, r"each step names the R or D ids it relies on")
        steps = re.search(r"^## Steps\n(.*?)(?=^## )", self.skel, re.M | re.S).group(1)
        lines = re.findall(r"^\d+\. \*\*F<n>\.\d+:\*\* .*\((R|D)", steps, re.M)
        self.assertGreaterEqual(len(lines), 2)


class FlowsIndex(unittest.TestCase):
    """R21.2."""

    def setUp(self):
        self.text = read("FLOWS-INDEX.md")

    def test_path_and_always_written(self):
        r = rules(self.text)
        self.assertIn("docs/flows/INDEX.md", r)
        self.assertIn("always written", r.lower())

    def test_one_line_per_flow_format(self):
        skel = skeleton(self.text)
        line = re.search(r"^- \*\*F<n>\*\* · <kind> · \[<kind>-<slug>\.md\]\(<kind>-<slug>\.md\) · <purpose>$",
                         skel, re.M)
        self.assertIsNotNone(line, "no one-line-per-flow format line (F-id, kind, file, purpose)")
        self.assertIn("one line per flow", rules(self.text).lower())

    def test_none_rule(self):
        self.assertRegex(rules(self.text), r"no flows.*`_None\._`")

    def test_fixed_headings(self):
        self.assertEqual(h2(skeleton(self.text)), ["Flows"])

    def test_read_by_matches_the_skills(self):
        """to-phase-doc greps flow files, never INDEX; the next F-id comes from the flow files
        and HISTORY (FLOW template, `flows.py next`), not from INDEX."""
        read_by = re.search(r"\*\*Read by:\*\*([^\n]*)", rules(self.text)).group(1)
        readers = read_by.split(". ")[0]  # the first sentence names who reads it
        self.assertNotIn("to-phase-doc", readers)
        self.assertNotRegex(readers, r"(?i)next free F-id")
        self.assertRegex(read_by, r"to-phase-doc doesn't read it")
        for name in ("to-flows", "grill-requirements", "wireframe"):
            self.assertIn(name, readers)

    def test_readme_row_read_by_matches(self):
        readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        row = re.search(r"^\| `flows/INDEX\.md` \|.*$", readme, re.M).group(0)
        read_by = row.strip("|").split("|")[-1]
        self.assertNotIn("to-phase-doc", read_by)
        for name in ("to-flows", "grill-requirements", "wireframe"):
            self.assertIn(name, read_by)


class JumppointIndex(unittest.TestCase):
    """R18.3, R21.6: the doc index links flows/INDEX.md, and VISUAL-IDENTITY.md when it exists."""

    def setUp(self):
        self.text = read("JUMPPOINT.md")
        m = re.search(r"^## The docs\n(.*)", skeleton(self.text), re.M | re.S)
        self.docs = m.group(1)

    def test_flows_index_row(self):
        self.assertRegex(self.docs, re.compile(r"^\| \[flows/INDEX\.md\]\(flows/INDEX\.md\) \|", re.M))

    def test_visual_identity_row_conditional(self):
        row = re.search(r"^\| \[VISUAL-IDENTITY\.md\]\(VISUAL-IDENTITY\.md\) \|(.*)$", self.docs, re.M)
        self.assertIsNotNone(row)
        self.assertRegex(row.group(1), r"[Oo]nly when it exists")
        self.assertRegex(rules(self.text), r"VISUAL-IDENTITY\.md.*only when it exists")
        self.assertIn("flows/INDEX.md", rules(self.text))


class JumppointNext(unittest.TestCase):
    """D23, D48: the next action is the step the user wrote; the all-done state is allowed;
    flow files are read by grepping for R-ids."""

    def setUp(self):
        self.text = read("JUMPPOINT.md")
        self.rules = rules(self.text)

    def test_next_rule_allows_all_done_and_user_written_step(self):
        nxt = re.search(r"- \*\*Next\*\*([^\n]*)", self.rules).group(1)
        self.assertNotIn("names exactly one phase", nxt)
        self.assertNotIn("the skill to run", nxt)
        self.assertRegex(nxt, r"user wrote")
        self.assertRegex(nxt, r"(?i)every phase is `✅`|all phases are `✅`")

    def test_skeleton_next_action_is_the_users_step(self):
        self.assertRegex(skeleton(self.text), r"\*\*Next action:\*\* <the next step the user wrote")

    def test_read_rule_for_flow_files(self):
        read_rules = re.search(r"^## Read rules\n(.*?)^## ", skeleton(self.text), re.M | re.S).group(1)
        self.assertRegex(read_rules, r"(?m)^- \*\*Flows:\*\*.*grep.*docs/flows/.*R-id")


class FlowsIndexWriters(unittest.TestCase):
    """R21.2, D36: the Written by line names the skills that really write it."""

    def test_written_by_names_every_writer(self):
        line = re.search(r"\*\*Written by:\*\*([^\n]*)", rules(read("FLOWS-INDEX.md"))).group(1)
        for name in ("grill-requirements", "restructure", "merge-docs", "to-flows"):
            self.assertIn(name, line)


def readme_row(first_cell):
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md"),
              encoding="utf-8") as f:
        for line in f:
            if line.startswith(f"| {first_cell} |"):
                return [c.strip() for c in line.strip().strip("|").split("|")]
    raise AssertionError(f"no README row for {first_cell}")


class ReadmeRows(unittest.TestCase):
    """README's skill and doc tables name what each skill reads and writes."""

    def test_update_jumppoint_is_not_offered_by_every_skill(self):
        row = readme_row("`update-jumppoint`")[1]
        self.assertNotIn("every writing skill", row)
        self.assertIn("end of implement-phase", row)
        self.assertRegex(row, r"except tweak, wireframe and to-flows in brief mode")
        self.assertIn("§ Offer protocol", row)

    def test_grill_requirements_writes_flows(self):
        self.assertIn("flows/INDEX.md", readme_row("`grill-requirements`")[3])
        self.assertIn("to-flows", readme_row("`grill-requirements`")[3])

    def test_to_phase_doc_reads_visual_identity_and_flows(self):
        reads = readme_row("`to-phase-doc`")[2]
        self.assertIn("VISUAL-IDENTITY", reads)
        self.assertRegex(reads, r"flow files.*R-id")

    def test_implement_phase_writes_jumppoint_and_handover(self):
        writes = readme_row("`implement-phase`")[3]
        self.assertIn("JUMPPOINT", writes)
        self.assertRegex(writes, r"push|PR")
        self.assertRegex(writes, r"merge mode")

    def test_prototype_writes_visual_identity(self):
        self.assertIn("VISUAL-IDENTITY.md", readme_row("`prototype`")[3])

    def test_flows_row_is_read_by_implement_phase_for_dev_overrides(self):
        row = readme_row("`flows/<kind>-<slug>.md`")
        self.assertIn("implement-phase", row[3])
        self.assertIn("dev-*.md", row[3])

    def test_index_row_names_all_writers(self):
        for name in ("grill-requirements", "restructure", "merge-docs", "to-flows"):
            self.assertIn(name, readme_row("`flows/INDEX.md`")[2])


if __name__ == "__main__":
    unittest.main()
