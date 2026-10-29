"""Contract and isolated installer tests for the shipped user instruction template."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from skillbundle import user_agents


class UserWorkflowInstructionsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve() / "custom codex"
        self.env = {"CODEX_HOME": str(self.home)}
        self.source = (ROOT / user_agents.SOURCE).read_bytes()

    def test_global_template_matches_understand_deliver_contract(self):
        text = self.source.decode("utf-8")
        for required in ("Understand → Deliver", "Clarification does not reset delivery intent",
                         "STOP the delivery flow", "No mandatory Design Doc",
                         "A literal command", "stop all task mutations"):
            self.assertIn(required.casefold(), text.casefold())
        for old_rule in ("### Design\n", "## Approval Rules\n",
                         "Explicit human approval is required before implementing"):
            self.assertNotIn(old_rule, text)
        self.assertIn("independent review is a separate gate", text)
        self.assertIn("High-risk operations need appropriate explicit authorization", text)

    def test_fresh_install_uses_new_template(self):
        user_agents.install(ROOT, self.env)
        self.assertEqual((self.home / "AGENTS.md").read_bytes(), self.source)
        self.assertFalse((self.home / "skillbundle-backups").exists())

    def test_existing_instructions_are_backed_up_before_replacement(self):
        self.home.mkdir()
        original = b"# My instructions\nDesign -> Human approval -> Implement\nprivate notes\n"
        (self.home / "AGENTS.md").write_bytes(original)
        user_agents.install(ROOT, self.env)
        backups = list((self.home / "skillbundle-backups").glob("AGENTS-*.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)
        self.assertEqual(backups[0].stat().st_mode & 0o777, 0o600)
        self.assertEqual((self.home / "AGENTS.md").read_bytes(), self.source)

    def test_reinstall_is_idempotent(self):
        self.home.mkdir()
        (self.home / "AGENTS.md").write_text("previous instructions\n")
        user_agents.install(ROOT, self.env)
        before = {p.name: p.read_bytes() for p in (self.home / "skillbundle-backups").iterdir()}
        self.assertIn("unchanged:", user_agents.install(ROOT, self.env))
        after = {p.name: p.read_bytes() for p in (self.home / "skillbundle-backups").iterdir()}
        self.assertEqual(before, after)

    def test_preflight_is_non_mutating(self):
        user_agents.preflight(ROOT, self.env)
        self.assertFalse(self.home.exists())
        self.home.mkdir()
        target = self.home / "AGENTS.md"
        target.write_text("keep my instructions\n")
        before = target.read_bytes()
        user_agents.preflight(ROOT, self.env)
        self.assertEqual(target.read_bytes(), before)
        self.assertEqual(list(self.home.iterdir()), [target])

    def test_symlink_target_is_not_replaced(self):
        self.home.mkdir()
        outside = Path(self.tmp.name) / "outside.md"
        outside.write_text("do not touch\n")
        (self.home / "AGENTS.md").symlink_to(outside)
        with self.assertRaises(ValueError):
            user_agents.install(ROOT, self.env)
        self.assertEqual(outside.read_text(), "do not touch\n")
        self.assertTrue((self.home / "AGENTS.md").is_symlink())
        self.assertFalse((self.home / "skillbundle-backups").exists())


if __name__ == "__main__":
    unittest.main()
