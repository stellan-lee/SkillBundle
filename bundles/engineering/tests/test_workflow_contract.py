"""Offline instruction-contract regressions, not live Codex behavior evaluations."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("investigate", "deliver-pr")


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class WorkflowContractTests(unittest.TestCase):
    def test_shared_understand_and_dispatch_copies_match(self):
        for method in ("understand.md", "dispatch.md"):
            with self.subTest(method=method):
                a = read(f"skills/investigate/references/{method}")
                b = read(f"skills/deliver-pr/references/{method}")
                self.assertEqual(a, b)

    def test_understand_precedes_delivery(self):
        text = read("skills/deliver-pr/SKILL.md")
        self.assertLess(text.index("## 1. Understand — read-only"),
                        text.index("## 2. Deliver — implement, test, verify, PR"))
        self.assertIn("STOP the delivery flow", text)
        self.assertIn("before the gate passes", text)

    def test_all_four_requirements_are_established(self):
        for name in SKILLS:
            text = read(f"skills/{name}/references/understand.md")
            for field in ("Goal", "Expected Behavior", "Scope", "Acceptance Criteria"):
                with self.subTest(skill=name, field=field):
                    self.assertIn(f"**{field}**", text)
        self.assertIn("not mandatory headings or a user form", text)

    def test_repository_inspection_and_missing_access(self):
        text = read("skills/deliver-pr/references/understand.md")
        for required in ("inspect the relevant repository before judging readiness",
                         "affected implementation", "interfaces/configuration", "relevant tests",
                         "repository access is unavailable", "STOP", "no existing repository"):
            self.assertIn(required, text)

    def test_delivery_intent_survives_clarification(self):
        text = read("skills/deliver-pr/references/understand.md")
        self.assertIn("Clarification preserves this intent", text)
        self.assertIn("automatically without another command or approval", text)
        self.assertIn("does not reset DELIVER", text)

    def test_discussion_and_acknowledgement_do_not_authorize_writes(self):
        text = read("skills/investigate/references/understand.md")
        self.assertIn("Clear requirements do not authorize implementation", text)
        self.assertIn('acknowledgement such as "OK"', text)
        self.assertIn("does not turn DISCUSS into DELIVER", text)
        self.assertIn("plain language is sufficient", text)

    def test_later_stop_overrides_original_intent(self):
        text = read("skills/deliver-pr/references/understand.md")
        self.assertIn('"do not implement yet" overrides earlier delivery intent', text)
        self.assertIn("**UNKNOWN**", text)
        self.assertIn("Remain read-only", text)

    def test_read_only_disallows_experiments_and_artifacts(self):
        text = read("skills/investigate/references/understand.md")
        for prohibited in ("Do not edit project files", "write fixtures or prototypes",
                           "Do not run tests/builds/reproductions", "caches, artifacts",
                           "Do not dispatch `implementer`, `test_author`",
                           "workspace-write `behavior_verifier`", "remote API mutations"):
            self.assertIn(prohibited, text)

    def test_unclear_gate_stops_all_implementation_slices(self):
        text = read("skills/deliver-pr/references/understand.md")
        self.assertIn("Do not start independent implementation slices", text)
        self.assertIn("Never invent unresolved product behavior", text)
        self.assertIn("assumptions in a PR later does not satisfy this gate", text)
        self.assertNotIn("Continue independent safe work", read("skills/deliver-pr/SKILL.md"))

    def test_late_ambiguity_preserves_work_and_returns_to_understand(self):
        text = read("skills/deliver-pr/references/understand.md")
        self.assertIn("stop all task mutations and return to Understand", text)
        self.assertIn("Preserve partial changes and unrelated user work", text)
        self.assertIn("Reconcile any active writers", text)
        self.assertIn("rerun affected verification/review", text)

    def test_no_design_artifact_or_preapproval_loop(self):
        for name in SKILLS:
            text = read(f"skills/{name}/SKILL.md")
            self.assertIn("references/understand.md", text)
            self.assertNotIn("references/plan.md", text)
            self.assertNotIn("references/scope-review.md", text)
            self.assertNotIn("plan the user can approve", text)
        self.assertFalse((ROOT / "skills/investigate/references/plan.md").exists())
        self.assertFalse((ROOT / "skills/investigate/references/scope-review.md").exists())
        self.assertIn("not a mandatory design gate", read("skills/deliver-pr/SKILL.md"))

    def test_resume_retains_intent_and_has_no_understand_checkpoint_write(self):
        text = read("skills/deliver-pr/references/resume.md")
        self.assertIn("Preserve the original intent", text)
        self.assertIn("Never write checkpoints during Understand", text)
        self.assertIn("remain read-only and recover it", text)
        self.assertIn("No repeated design approval", text)

    def test_dispatch_is_phase_aware(self):
        text = read("skills/deliver-pr/references/dispatch.md")
        self.assertIn("During Understand, dispatch only read-only analysis", text)
        self.assertIn("neither is a mandatory design/approval stage", text)
        self.assertIn("stop all task mutations", text)
        self.assertIn("one writer per worktree", text)

    def test_delivery_validation_review_and_safety_remain(self):
        text = read("skills/deliver-pr/SKILL.md")
        for required in ("No separate `$investigate`, design approval, or shipping command is required.",
                         "Ship the Draft PR automatically", "Escalate only genuine exceptions",
                         "Never invoke implicitly", "independent current-candidate PASS",
                         "PASS / FAIL / BLOCKED / NOT RUN", "Never merge", "Pending CI is stated"):
            self.assertIn(required, text)
        self.assertIn("read-only skill", read("skills/investigate/SKILL.md"))

    def test_existing_skill_metadata_remains_compatible(self):
        for name in SKILLS:
            text = read(f"skills/{name}/SKILL.md")
            self.assertTrue(text.startswith("---\n"))
            self.assertIn(f"\nname: {name}\n", text)
            self.assertLessEqual(len(text.splitlines()), 100)
            metadata = read(f"skills/{name}/agents/openai.yaml")
            self.assertIn("allow_implicit_invocation: false", metadata)
            self.assertIn(f"${name}", metadata)
            self.assertNotIn("plan for approval", metadata)
            for key in ("display_name", "short_description", "default_prompt"):
                match = re.search(r"^  " + key + r": (.+)$", metadata, re.M)
                self.assertIsNotNone(match)
                self.assertTrue(json.loads(match.group(1)))

    def test_evaluation_cases_are_explicitly_not_live_results(self):
        text = read("evals/cases.md")
        self.assertIn("not executed by unit tests", text)
        for case in ("Clear delivery request", "Unclear delivery request", "Clear discussion-only request",
                     "Clarification preserves delivery intent", "User cancels execution", "Late material ambiguity",
                     "Global AGENTS routing", "Lost context on resume"):
            self.assertIn(case, text)
        self.assertNotIn("Missing approval |", text)


if __name__ == "__main__":
    unittest.main()
