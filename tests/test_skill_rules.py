"""Static checks on the pack's SKILL.md files: the rules a reviewer would otherwise
check by eye (N2.2 done-when lines, CONVENTIONS pointers, attribution, read bounds).

Run: python3 -m unittest tests/test_skill_rules.py
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def skill(name):
    return read(os.path.join(ROOT, "skills", name, "SKILL.md"))


def section(text, heading):
    """The body of the `## <heading>` section, up to the next `## `.
    Fenced code is dropped first, so a `## ` inside an example doesn't end the section."""
    text = re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.M | re.S)
    m = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def steps(text):
    """The numbered steps of a skill's Process or Steps section, as (number, body).

    A skill writes its steps one of two ways: `### N. Title` headings, or a top-level
    `N. **Title.**` list. Headings win when both appear (the list is then sub-steps).
    """
    body = section(text, "Process") or section(text, "Steps")
    if body is None:
        return []
    heads = list(re.finditer(r"^### (\d+)\. ", body, re.M))
    marks = heads or list(re.finditer(r"^(\d+)\. \*\*", body, re.M))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        out.append((m.group(1), body[m.start():end]))
    return out


class EveryStepHasDoneWhen(unittest.TestCase):
    """N2.2: every skill step ends with a done-when check."""

    def test_every_skill_has_steps(self):
        for path in SKILLS:
            with self.subTest(skill=os.path.basename(os.path.dirname(path))):
                self.assertTrue(steps(read(path)), "no numbered steps under Process or Steps")

    def test_every_step_has_done_when(self):
        for path in SKILLS:
            name = os.path.basename(os.path.dirname(path))
            for num, body in steps(read(path)):
                with self.subTest(skill=name, step=num):
                    self.assertIn("Done when", body)


    def test_every_step_of_prototype_branches_has_done_when(self):
        """prototype's LOGIC.md and UI.md are numbered steps too."""
        for branch in ("LOGIC.md", "UI.md"):
            text = read(os.path.join(ROOT, "skills", "prototype", branch))
            found = steps(text)
            self.assertTrue(found, f"{branch} has no numbered steps")
            for num, body in found:
                with self.subTest(branch=branch, step=num):
                    self.assertIn("Done when", body)


class PointersNotRestatements(unittest.TestCase):
    """CONVENTIONS preamble: skills point to its rules and never restate them."""

    def test_to_phase_doc_points_to_next_free_id(self):
        text = skill("to-phase-doc")
        self.assertNotIn("one above the highest D", text)
        self.assertIn("§ IDs", text)

    def test_restructure_points_to_entry_shape(self):
        text = skill("restructure")
        self.assertNotIn("- **<D-id>:** <decision>. <why>. Rejected: <alternatives>.", text)
        self.assertIn("§ HISTORY entries", text)

    def test_amend_glossary_step_points_to_template(self):
        body = dict(steps(skill("amend")))["9"]
        self.assertNotIn("sorted, one line", body)
        self.assertIn("templates/GLOSSARY.md", body)


ADAPTED = {"to-phase-doc": "to-spec", "to-tasks": "to-tickets",
           "implement-phase": "implement-spec", "tdd": "tdd", "review-phase": "code-review"}


class Attribution(unittest.TestCase):
    """R1.3: the five adapted skills name their source in one wording."""

    def test_one_wording(self):
        for name, source in ADAPTED.items():
            with self.subTest(skill=name):
                self.assertRegex(skill(name), rf"(?m)^_Adapted from Matt Pocock's `{re.escape(source)}` "
                                              r"skill \(MIT; see README § NOTICE and LICENSE\)\. ")

    def test_no_dangling_notice_file(self):
        for path in SKILLS:
            with self.subTest(skill=os.path.basename(os.path.dirname(path))):
                self.assertNotIn("see NOTICE)", read(path))


class ToPlanReadIsBounded(unittest.TestCase):
    """N1.3: to-plan reads only the Decisions and Open Questions sections, not to EOF."""

    def test_no_read_to_end_of_file(self):
        text = skill("to-plan")
        self.assertNotIn(",$p'", text)
        self.assertIn("^## (Decisions|Open Questions)", text)


class ToPlanAsksOneOrSeveral(unittest.TestCase):
    """R4.4 (D31): to-plan asks "one phase or several?" before grouping any R-ids."""

    def setUp(self):
        self.step2 = dict(steps(skill("to-plan")))["2"]

    def test_question_comes_before_grouping(self):
        ask = self.step2.find("one phase or several?")
        self.assertNotEqual(ask, -1, "step 2 doesn't ask 'one phase or several?'")
        self.assertLess(ask, self.step2.find("- **Unit:**"), "the question must come before the grouping rules")

    def test_one_puts_every_in_scope_r_id_in_a_single_new_phase(self):
        self.assertRegex(self.step2, r"On \*\*one\*\*[^\n]*every In-Scope R-id[^\n]*single new phase")

    def test_several_plans_as_before(self):
        self.assertRegex(self.step2, r"On \*\*several\*\*")


class ImplementPhase(unittest.TestCase):
    """Fix-list items 1, 2, 3 and 9."""

    def setUp(self):
        self.text = skill("implement-phase")

    def test_plugin_root_fallback(self):
        self.assertRegex(self.text, r"`\$\{CLAUDE_PLUGIN_ROOT\}` is empty")

    def test_tdd_fallback_when_not_installed(self):
        self.assertIn("skills/tdd/SKILL.md", section(self.text, "Steps"))

    def test_clears_stale_flags(self):
        body = dict(steps(self.text))["1"]
        self.assertIn("**Stale:**", body)

    def test_brief_has_fixture_and_budget_slots(self):
        body = dict(steps(self.text))["2"]
        self.assertIn("<fixtures>", body)
        self.assertIn("<headless-run budget>", body)

    def test_ends_with_jumppoint_on_the_phase_branch_not_the_offer(self):
        """R7.6, D30, D48: no offer question; update-jumppoint runs with the two-step relay
        in the jumppoint worktree and is committed on the phase branch by the script."""
        body = dict(steps(self.text))["5"]
        self.assertIn("jumppoint --phase NN", body)
        self.assertIn("land --phase NN --jumppoint", body)
        self.assertIn("update-jumppoint", body)
        self.assertIn("§ Offer protocol step 4", body)
        self.assertRegex(body, r"[Ss]uggested next step")
        self.assertRegex(body, r"[Dd]on't ask[^.]*update JUMPPOINT now\?")
        self.assertIn("never on the default branch", body)

    def test_after_a_merge_the_new_window_command_names_no_branch(self):
        """R9.6: step 5's line named the phase branch, which step 6 may have merged."""
        body = dict(steps(self.text))["7"]
        self.assertRegex(body, r"(?i)step 6 merged it[^\n]*pull[^\n]*`/budhilthijm-skills:gather-jumppoint`")

    def test_unmerged_blocker_asks_wait_or_stack(self):
        """R7.8, D42: the first claim's exit 4 is asked each time: wait, or claim with --stack."""
        body = dict(steps(self.text))["2"]
        self.assertIn("Exit 4", body)
        self.assertRegex(body, r"[Ww]ait[^.]*stack|stack[^.]*[Ww]ait")
        self.assertIn("--stack", body)
        self.assertIn("each time", body)
        self.assertIn("Exit 4", section(self.text, "The script"))

    def test_parallel_phases_branch_from_main(self):
        """R7.9, D43."""
        self.assertRegex(section(self.text, "The script"), r"[Pp]arallel phases[^.]*from the default branch")

    def test_follows_a_dev_flow_override(self):
        """R2.9, D39: read docs/flows/dev-*.md first and follow it where it differs."""
        body = dict(steps(self.text))["1"]
        self.assertIn("docs/flows/dev-*.md", body)
        self.assertRegex(body, r"follow (it|the override) where it differs")
        self.assertIn("--base", body)

    def test_hands_over_by_merge_mode(self):
        """R7.7, D24, D41, D49, N6.4: handover acts on the merge mode; red or pending CI stops."""
        body = dict(steps(self.text))["6"]
        self.assertIn("handover --phase NN", body)
        for mode in ("`by hand`", "`push + PR`", "`push + watch CI + merge`"):
            with self.subTest(mode=mode):
                self.assertIn(mode, body)
        self.assertRegex(body, r"[Nn]o merge-mode decision[^.]*by hand")
        self.assertRegex(body, r"red or pending[^.]*no fix")
        self.assertIn("`- **D<n>:** Merge mode:` decision lines", body)
        self.assertRegex(body, r"last one wins")
        self.assertNotRegex(body, r"(?i)fix (the|a) (red |failing )?(CI|build)")

    def test_hand_over_runs_the_attribution_check_and_by_hand_names_it(self):
        """R22.2, D45, D46: the push modes run the check before the push; by hand names
        its command; pushed flagged commits are listed, a failed check stops; no hook."""
        body = dict(steps(self.text))["6"]
        self.assertRegex(body, r"check_attribution\.py --branch phase/NN-slug --base")
        self.assertRegex(body, r"before `git push`")
        self.assertIn("`cleaned", body)
        self.assertIn("`pushed", body)
        self.assertRegex(body, r"exits 1 with nothing pushed")
        conv = section(read(os.path.join(ROOT, "templates", "CONVENTIONS.md")), "Dev flow")
        self.assertIn("check_attribution.py", conv)
        self.assertIn("No git hook", conv)

    def test_hand_over_points_to_the_attribution_rules_instead_of_restating_them(self):
        """What the check flags and how it cleans live in README § Attribution check and
        CONVENTIONS § Dev flow; step 6 says only what to do with its output."""
        body = dict(steps(self.text))["6"]
        self.assertIn("README § Attribution check", body)
        self.assertIn("§ Dev flow", body)
        for restated in ("Generated with Claude Code", "trailer", "never rewritten"):
            with self.subTest(restated=restated):
                self.assertNotIn(restated, body)


class ToTasksCoversGuard(unittest.TestCase):
    """Fix-list item 7: a task covers only IDs of its own phase."""

    def test_covers_only_phase_ids(self):
        body = dict(steps(skill("to-tasks")))["4"]
        self.assertIn("names no ID outside the phase's meta line", body)


class PhaseDocsMatchTemplate(unittest.TestCase):
    """Fix-list item 6: live phase docs use the PHASE template's Testing Decisions labels."""

    LABELS = ["Seam:", "Fixtures:", "Checks:", "Acceptance for the phase:", "Prior art:"]

    def test_testing_labels(self):
        for path in sorted(glob.glob(os.path.join(ROOT, "docs", "phases", "*", "phase.md"))):
            body = section(read(path), "Testing Decisions") or ""
            labels = re.findall(r"^- \*\*([^*]+)\*\*", body, re.M)
            with self.subTest(phase=os.path.basename(os.path.dirname(path))):
                self.assertEqual(labels, self.LABELS)


class CrossSkillImports(unittest.TestCase):
    """S4: scripts that need update-status's rules import its script one way, at the top,
    and never copy its status table."""

    USERS = ["skills/amend/scripts/amend.py", "skills/amend/scripts/propagate.py",
             "skills/implement-phase/scripts/phase_git.py"]
    IMPORT = "import update_status  # noqa: E402  (update-status owns the status rules)"

    def test_one_documented_import_at_module_level(self):
        for rel in self.USERS:
            text = read(os.path.join(ROOT, rel))
            with self.subTest(script=rel):
                self.assertEqual(text.count(self.IMPORT), 1)
                self.assertIn("\n" + self.IMPORT + "\n", text)  # not indented inside a function
                self.assertNotRegex(text, r"(?m)^\s+sys\.path\.insert")
                self.assertNotRegex(text, r"from update_status import")

    def test_phase_git_takes_tags_from_update_status(self):
        text = read(os.path.join(ROOT, "skills/implement-phase/scripts/phase_git.py"))
        self.assertNotRegex(text, r'"✅" if status')
        self.assertIn("update_status.STATUSES", text)


class UpdateJumppointRelay(unittest.TestCase):
    """R9.4, D23, D48: update-jumppoint proposes a next step from the project's state and
    lets the user write it; in a subagent, through the two-step relay of CONVENTIONS."""

    def setUp(self):
        self.text = skill("update-jumppoint")

    def test_state_to_proposal_rules(self):
        body = self.text
        # Each project state names the skill it proposes.
        for state, proposal in [
            (r"no `docs/REQUIREMENTS\.md`", "grill-requirements"),
            (r"no PLAN", "to-plan"),
            (r"no folder under `docs/phases/`", "to-phase-doc"),
            (r"no `tasks/`", "to-tasks"),
            (r"frontier tasks", "implement-phase"),
            (r"every phase .*`✅`", "grill-requirements"),
        ]:
            with self.subTest(state=state):
                self.assertRegex(body, rf"(?m)^\s*- .*{state}.*`{proposal}`")
        self.assertIn("no fixed default", body)

    def test_two_step_relay(self):
        body = self.text
        self.assertIn("§ Offer protocol", body)
        # Subagent: proposal first, nothing written yet; then writes the answer, not the proposal.
        self.assertRegex(body, r"(?i)in a subagent.*reply with .*suggestion.*before writing")
        self.assertRegex(body, r"(?i)write.*the user's (answer|next step).*not the suggestion")
        self.assertRegex(body, r"(?i)by hand.*ask")
        self.assertIn("AI-generated suggested next steps:", body)


class GrillMergeModeAndFlows(unittest.TestCase):
    """R3.5, R21.2, R21.4 (D24, D38, D49): grill-requirements asks the merge mode only when no
    merge-mode decision exists, asks designated flow questions and hands the answers to one
    to-flows subagent, and writes INDEX.md as `_None._` when no flows are named."""

    MODES = ["`by hand`", "`push + PR`", "`push + watch CI + merge`"]

    def setUp(self):
        self.text = skill("grill-requirements")
        self.steps = steps(self.text)
        self.by_title = {re.match(r"### \d+\. ([^\n]+)", b).group(1): (n, b) for n, b in self.steps}

    def step(self, title):
        self.assertIn(title, self.by_title, f"no step titled {title!r}")
        return self.by_title[title]

    def test_merge_mode_question_only_when_no_decision(self):
        _, body = self.step("Merge mode")
        self.assertIn("§ Dev flow", body)
        for mode in self.MODES:
            self.assertIn(mode, body)
        self.assertRegex(body, r"`by hand` \(Recommended\)")
        # What each mode does is CONVENTIONS' to say, not restated here.
        self.assertRegex(body, r"§ Dev flow")
        self.assertNotRegex(body, r"(?i)opens a PR|watches CI|pushes the phase branch|you push and merge")
        # Asked only when grep finds no merge-mode decision line.
        self.assertIn("grep", body)
        self.assertRegex(body, r"Merge mode: ")
        self.assertRegex(body, r"(?i)already (has|holds) a merge-mode decision.*(skip|don't ask)")
        # Recorded as one D-id in the fixed wording, nothing after the mode.
        self.assertIn("- **D<n>:** Merge mode: <mode>", body)

    def test_flow_questions_are_designated(self):
        _, body = self.step("Flows")
        qs = re.findall(r"^\s*\d+\. \*\*[^*]+\*\*", body, re.M)
        self.assertGreaterEqual(len(qs), 3, "the flow questions are a numbered, named set")
        for word in ("trigger", "steps", "end state"):
            self.assertIn(word, body)

    def test_flows_go_to_one_to_flows_subagent_after_requirements(self):
        n_write, _ = self.step("Write and review")
        n, body = self.step("Write flows")
        self.assertGreater(int(n), int(n_write), "flows are written after REQUIREMENTS, so cited ids exist")
        self.assertRegex(body, r"(?i)one subagent")
        self.assertIn("to-flows", body)
        # to-flows owns the brief format; grill points to it instead of copying it.
        self.assertIn("skills/to-flows/SKILL.md` § Two ways in", body)
        self.assertNotIn("steps: <action>", body)
        self.assertRegex(body, r"(?i)exactly one line")
        self.assertRegex(body, r"(?i)show (the user )?that line as is")
        self.assertRegex(body, r"(?i)(never|don't) read .*flow files")
        self.assertIn("§ Offer protocol", body)

    def test_no_flows_leaves_index_none(self):
        _, body = self.step("Write flows")
        self.assertIn("FLOWS-INDEX.md", body)
        self.assertIn("`_None._`", body)
        self.assertIn("docs/flows/INDEX.md", body)

    def test_offer_jumppoint_stays_last(self):
        self.assertIn("Offer JUMPPOINT", self.steps[-1][1].splitlines()[0])


class ReadmeSkillStatus(unittest.TestCase):
    """P2: the README skills table shows every skill as built, none as planned (`⬜`)."""

    def test_no_planned_skills(self):
        readme = read(os.path.join(ROOT, "README.md"))
        rows = [l for l in readme.splitlines() if re.match(r"^\| `[a-z-]+` \|", l)]
        self.assertEqual(len(rows), len(SKILLS))
        self.assertFalse([l for l in rows if l.rstrip().endswith("`⬜` |")])


class AmendAdditions(unittest.TestCase):
    """R11.4, R11.5: amend's instructions for a queued idea and a new child."""

    def section(self):
        return re.search(r"^## Additions\n(.*?)(?=^## )", skill("amend"), re.M | re.S).group(1)

    def test_both_go_through_the_script(self):
        self.assertIn("--queue", self.section())
        self.assertIn("--add-child", self.section())

    def test_a_queued_idea_asks_nothing_about_scope(self):
        queued = re.search(r"^### A queued idea\n(.*?)(?=^### )", self.section(), re.M | re.S).group(1)
        self.assertIn("Ask nothing about scope", queued)
        self.assertNotIn("AskUserQuestion", queued)

    def test_the_first_step_sends_additions_there(self):
        self.assertIn("§ Additions", dict(steps(skill("amend")))["1"])


class PluginRootFallback(unittest.TestCase):
    def test_phase_06_skills_share_one_plugin_root_fallback(self):
        """One wording for an empty ${CLAUDE_PLUGIN_ROOT} in the skills phase 06 added."""
        wording = "If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md."
        for name in ("prototype", "wireframe", "to-flows", "merge-docs"):
            with self.subTest(skill=name):
                text = skill(name)
                self.assertIn(wording, text)
                self.assertNotIn("checkout path in its place", text)


if __name__ == "__main__":
    unittest.main()
